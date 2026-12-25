#!/usr/bin/env node

import { spawnSync } from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const skillsRoot = path.join(repoRoot, 'skills');
const codexRoot = process.env.CODEX_HOME || path.join(os.homedir(), '.codex');

function parseArgs(argv) {
  const args = [...argv];
  const command = args.shift() || 'status';
  let destinations = [path.join(codexRoot, 'skills'), path.join(os.homedir(), '.agents', 'skills')];

  while (args.length) {
    const flag = args.shift();
    if (flag === '--dest' && args.length) destinations = [path.resolve(args.shift())];
    else throw new Error(`Unknown or incomplete option: ${flag}`);
  }

  return { command, destinations: [...new Set(destinations)] };
}

async function exists(filePath) {
  try {
    await fs.lstat(filePath);
    return true;
  } catch (error) {
    if (error.code === 'ENOENT') return false;
    throw error;
  }
}

async function discoverSkills() {
  if (!(await exists(skillsRoot))) return [];
  const entries = await fs.readdir(skillsRoot, { withFileTypes: true });
  const skills = [];

  for (const entry of entries) {
    if (!entry.isDirectory() || entry.name.startsWith('.')) continue;
    const source = path.join(skillsRoot, entry.name);
    if (await exists(path.join(source, 'SKILL.md'))) skills.push({ name: entry.name, source });
  }

  return skills.sort((a, b) => a.name.localeCompare(b.name));
}

async function inspectTarget(skill, dest) {
  const target = path.join(dest, skill.name);
  const legacySource = path.join(repoRoot, skill.name);

  try {
    const stat = await fs.lstat(target);
    if (!stat.isSymbolicLink()) return { state: 'conflict', target, detail: 'target exists and is not a symlink' };

    const link = await fs.readlink(target);
    const resolved = path.resolve(path.dirname(target), link);
    if (resolved === skill.source) return { state: 'linked', target };
    if (resolved === legacySource) return { state: 'outdated', target, detail: `legacy symlink points to ${resolved}` };
    return { state: 'conflict', target, detail: `symlink points to ${resolved}` };
  } catch (error) {
    if (error.code === 'ENOENT') return { state: 'missing', target };
    throw error;
  }
}

function printResult(skill, result) {
  const labels = {
    linked: 'OK',
    missing: 'MISSING',
    outdated: 'OUTDATED',
    created: 'CREATED',
    updated: 'UPDATED',
    conflict: 'CONFLICT',
  };
  const detail = result.detail ? ` — ${result.detail}` : '';
  console.log(`${labels[result.state].padEnd(8)} ${skill.name}${detail}`);
}

async function status(dest) {
  const skills = await discoverSkills();
  if (!skills.length) throw new Error(`No skill directories found in ${skillsRoot}`);

  let conflicts = 0;
  let missing = 0;
  let outdated = 0;
  for (const skill of skills) {
    const result = await inspectTarget(skill, dest);
    printResult(skill, result);
    if (result.state === 'conflict') conflicts += 1;
    if (result.state === 'missing') missing += 1;
    if (result.state === 'outdated') outdated += 1;
  }

  const extra = outdated ? `, ${outdated} outdated` : '';
  console.log(`\n${skills.length} skill(s): ${conflicts} conflict(s), ${missing} missing${extra}.`);
  return conflicts ? 1 : 0;
}

async function sync(dest) {
  const skills = await discoverSkills();
  if (!skills.length) throw new Error(`No skill directories found in ${skillsRoot}`);
  await fs.mkdir(dest, { recursive: true });

  let conflicts = 0;
  for (const skill of skills) {
    const result = await inspectTarget(skill, dest);
    if (result.state === 'missing') {
      await fs.symlink(skill.source, result.target, 'dir');
      printResult(skill, { ...result, state: 'created' });
    } else if (result.state === 'outdated') {
      await fs.unlink(result.target);
      await fs.symlink(skill.source, result.target, 'dir');
      printResult(skill, { ...result, state: 'updated', detail: undefined });
    } else {
      printResult(skill, result);
      if (result.state === 'conflict') conflicts += 1;
    }
  }

  if (conflicts) console.error(`\nStopped with ${conflicts} conflict(s). Existing targets were not changed.`);
  return conflicts ? 1 : 0;
}

async function validate() {
  const skills = await discoverSkills();
  const validator = path.join(codexRoot, 'skills', '.system', 'skill-creator', 'scripts', 'quick_validate.py');
  if (!(await exists(validator))) throw new Error(`Codex skill validator not found: ${validator}`);
  const localPython = path.join(repoRoot, '.venv', 'bin', 'python3');
  const python = await exists(localPython) ? localPython : 'python3';
  const dependencyCheck = spawnSync(python, ['-c', 'import yaml'], { encoding: 'utf8' });
  if (dependencyCheck.error) throw dependencyCheck.error;
  if (dependencyCheck.status !== 0) {
    throw new Error(`PyYAML is unavailable in ${python}. See docs/skill-development.md.\n${dependencyCheck.stderr.trim()}`);
  }

  let failures = 0;
  for (const skill of skills) {
    const result = spawnSync(python, [validator, skill.source], { encoding: 'utf8' });
    if (result.status === 0) console.log(`OK       ${skill.name}`);
    else {
      failures += 1;
      console.error(`INVALID  ${skill.name}`);
      if (result.stdout.trim()) console.error(result.stdout.trim());
      if (result.stderr.trim()) console.error(result.stderr.trim());
    }
  }

  console.log(`\n${skills.length} skill(s): ${failures} validation failure(s).`);
  return failures ? 1 : 0;
}

async function forDestinations(destinations, operation) {
  let code = 0;
  for (const dest of destinations) {
    console.log(dest);
    if (await operation(dest)) code = 1;
  }
  return code;
}

async function update(destinations) {
  const validationCode = await validate();
  if (validationCode) return validationCode;
  return forDestinations(destinations, sync);
}

async function selfTest() {
  const tempDest = await fs.mkdtemp(path.join(os.tmpdir(), 'wdskills-'));
  try {
    if (await sync(tempDest)) throw new Error('initial sync failed');
    if (await status(tempDest)) throw new Error('status after sync failed');

    const [first] = await discoverSkills();
    const target = path.join(tempDest, first.name);
    await fs.unlink(target);
    await fs.symlink(path.join(repoRoot, first.name), target, 'dir');
    const outdated = await inspectTarget(first, tempDest);
    if (outdated.state !== 'outdated') throw new Error('legacy symlink was not detected as outdated');
    if (await sync(tempDest)) throw new Error('legacy symlink migration failed');
    const migrated = await inspectTarget(first, tempDest);
    if (migrated.state !== 'linked') throw new Error('legacy symlink was not migrated to skills/');

    await fs.unlink(target);
    await fs.mkdir(target);
    const conflict = await inspectTarget(first, tempDest);
    if (conflict.state !== 'conflict') throw new Error('real-directory conflict was not detected');

    console.log('\nSELF-TEST PASSED');
    return 0;
  } finally {
    await fs.rm(tempDest, { recursive: true, force: true });
  }
}

async function main() {
  const { command, destinations } = parseArgs(process.argv.slice(2));
  if (command === 'update') return update(destinations);
  if (command === 'status') return forDestinations(destinations, status);
  if (command === 'sync') return forDestinations(destinations, sync);
  if (command === 'validate') return validate();
  if (command === 'test') return selfTest();
  throw new Error('Usage: manage-skills.mjs <update|status|sync|validate|test> [--dest PATH]');
}

main()
  .then(code => { process.exitCode = code; })
  .catch(error => {
    console.error(`ERROR: ${error.message}`);
    process.exitCode = 1;
  });
