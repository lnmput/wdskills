/**
 * Sketch Note Cards — Deterministic Hand-Drawn SVG Engine
 *
 * Principles:
 * 1. Layout first (HTML/CSS), measure after fonts load, stroke SVG underneath.
 * 2. Double-pass ink strokes (bold skeleton + light offset re-stroke).
 * 3. Corner overshoot + subtle quadratic bow.
 * 4. Fixed Park-Miller LCG PRNG seed per card for pixel-identical determinism.
 */

(function (global) {
  function createBrush(seedInit, theme) {
    let seed = seedInit || 2026;
    let ink = '';
    const t = Object.assign(
      {
        ink: '#1D1D1B',
        accent: '#C84B31',
        highlight: '#FFE985',
        highlightAlt: '#FFDC55',
        highlightLight: '#FFFBE6',
        loose: false,
      },
      theme || {}
    );

    const rand = () => {
      seed = (seed * 16807) % 2147483647;
      return seed / 2147483647;
    };
    const off = (n) => (rand() - 0.5) * 2 * n;
    const fmt = (n) => Number(n.toFixed(1));

    const addPath = (d, color, w, alpha, dash) => {
      const dashAttr = dash ? ` stroke-dasharray="${dash}"` : '';
      ink += `<path d="${d}" fill="none" stroke="${color}" stroke-width="${fmt(w)}" stroke-opacity="${alpha}" stroke-linecap="round" stroke-linejoin="round"${dashAttr}/>`;
    };

    function line(x1, y1, x2, y2, opts = {}) {
      const len = Math.hypot(x2 - x1, y2 - y1);
      if (len < 0.5) return;
      const ux = (x2 - x1) / len;
      const uy = (y2 - y1) / len;
      const color = opts.color || t.ink;
      const over = opts.over !== undefined ? opts.over : t.loose ? 7 : 3;
      const bowFactor = t.loose ? 0.05 : 0.018;
      const maxBow = t.loose ? 14 : 5;
      const weightScale = opts.weightScale || 1;
      const passes = opts.singlePass
        ? [[1.6 * weightScale, 0.88, 0.45]]
        : [
            [1.75 * weightScale, 0.92, 0.5],
            [1.05 * weightScale, 0.42, 1.5],
          ];

      for (const [w, alpha, slip] of passes) {
        const a = over ? over + rand() * 3.5 : 0;
        const b = over ? over + rand() * 3.5 : 0;
        const bow = off(Math.min(maxBow, len * bowFactor));
        const px = x1 - ux * a + off(slip);
        const py = y1 - uy * a + off(slip);
        const qx = x2 + ux * b + off(slip);
        const qy = y2 + uy * b + off(slip);
        const mx = (px + qx) / 2 - uy * bow;
        const my = (py + qy) / 2 + ux * bow;
        addPath(
          `M${fmt(px)} ${fmt(py)}Q${fmt(mx)} ${fmt(my)} ${fmt(qx)} ${fmt(qy)}`,
          color,
          w,
          alpha,
          opts.dash
        );
      }
    }

    function marker(x, y, w, h, opts = {}) {
      const base = opts.color || t.highlight;
      const alt = opts.altColor || t.highlightAlt;
      const light = opts.lightColor || t.highlightLight;
      const padX = opts.padX ?? 2;
      const padY = opts.padY ?? 1;
      const rx = x - padX;
      const ry = y - padY;
      const rw = w + padX * 2;
      const rh = h + padY * 2;
      ink += `<rect x="${fmt(rx)}" y="${fmt(ry)}" width="${fmt(rw)}" height="${fmt(rh)}" rx="4" fill="${base}" fill-opacity="0.88"/>`;
      const step = Math.max(7, Math.min(13, rh / 3.5));
      for (let at = ry + 6; at < ry + rh - 3; at += step + rand() * 5) {
        const strokeColor = rand() < 0.28 ? light : alt;
        addPath(
          `M${fmt(rx + 4)} ${fmt(at)}L${fmt(rx + rw - 4)} ${fmt(at - 2.5 + off(2))}`,
          strokeColor,
          3.2 + rand() * 5.5,
          0.65
        );
      }
    }

    function hachure(x, y, w, h, opts = {}) {
      const gap = opts.gap || 7;
      const color = opts.color || t.ink;
      const alpha = opts.alpha || 0.34;
      for (let d = -h; d < w + h; d += gap + rand() * 2.5) {
        const x1 = x + Math.max(0, d);
        const y1 = y + Math.max(0, -d);
        const x2 = x + Math.min(w, d + h);
        const y2 = y + Math.min(h, w - d);
        if (Math.hypot(x2 - x1, y2 - y1) > 4) {
          addPath(
            `M${fmt(x1 + off(0.8))} ${fmt(y1 + off(0.8))}L${fmt(x2 + off(0.8))} ${fmt(y2 + off(0.8))}`,
            color,
            1.25,
            alpha
          );
        }
      }
    }

    function rect(x, y, w, h, opts = {}) {
      if (opts.fill) {
        ink += `<rect x="${fmt(x)}" y="${fmt(y)}" width="${fmt(w)}" height="${fmt(h)}" fill="${opts.fill}"/>`;
      }
      if (opts.highlight) marker(x, y, w, h);
      if (opts.hachure) hachure(x, y, w, h, { color: opts.hachureColor || t.ink });
      line(x, y, x + w, y, opts);
      line(x + w, y, x + w, y + h, opts);
      line(x + w, y + h, x, y + h, opts);
      line(x, y + h, x, y, opts);
    }

    function roundRect(x, y, w, h, r = 12, opts = {}) {
      const rad = Math.min(r, w / 2, h / 2);
      if (opts.fill) {
        ink += `<rect x="${fmt(x)}" y="${fmt(y)}" width="${fmt(w)}" height="${fmt(h)}" rx="${fmt(rad)}" fill="${opts.fill}"/>`;
      }
      if (opts.highlight) marker(x, y, w, h);
      const color = opts.color || t.ink;
      const passes = [
        [1.75, 0.92, 0.45],
        [1.0, 0.42, 1.4],
      ];
      for (const [sw, alpha, slip] of passes) {
        const p = (px, py) => `${fmt(px + off(slip))} ${fmt(py + off(slip))}`;
        const d = [
          `M${p(x + rad, y)}`,
          `Q${p(x + w / 2, y + off(2))} ${p(x + w - rad, y)}`,
          `Q${p(x + w, y)} ${p(x + w, y + rad)}`,
          `Q${p(x + w + off(2), y + h / 2)} ${p(x + w, y + h - rad)}`,
          `Q${p(x + w, y + h)} ${p(x + w - rad, y + h)}`,
          `Q${p(x + w / 2, y + h + off(2))} ${p(x + rad, y + h)}`,
          `Q${p(x, y + h)} ${p(x, y + h - rad)}`,
          `Q${p(x + off(2), y + h / 2)} ${p(x, y + rad)}`,
          `Q${p(x, y)} ${p(x + rad, y)}`,
        ].join(' ');
        addPath(d, color, sw, alpha, opts.dash);
      }
    }

    function diamond(x, y, w, h, opts = {}) {
      const cx = x + w / 2;
      const cy = y + h / 2;
      if (opts.highlight) {
        ink += `<polygon points="${fmt(cx)},${fmt(y)} ${fmt(x + w)},${fmt(cy)} ${fmt(cx)},${fmt(y + h)} ${fmt(x)},${fmt(cy)}" fill="${t.highlight}" fill-opacity="0.88"/>`;
      }
      const lineOpts = Object.assign({}, opts, { over: 2 });
      line(cx, y, x + w, cy, lineOpts);
      line(x + w, cy, cx, y + h, lineOpts);
      line(cx, y + h, x, cy, lineOpts);
      line(x, cy, cx, y, lineOpts);
    }

    function cylinder(x, y, w, h, opts = {}) {
      const ry = Math.min(12, h * 0.2);
      const cx = x + w / 2;
      const color = opts.color || t.ink;
      if (opts.highlight) marker(x, y + ry * 0.5, w, h - ry);
      const passes = [
        [2.3, 0.94, 0.6],
        [1.35, 0.45, 1.8],
      ];
      for (const [sw, alpha, slip] of passes) {
        const dTop = `M${fmt(x + off(slip))} ${fmt(y + ry + off(slip))} C${fmt(x)} ${fmt(y - ry * 0.35)} ${fmt(x + w)} ${fmt(y - ry * 0.35)} ${fmt(x + w + off(slip))} ${fmt(y + ry + off(slip))} C${fmt(x + w)} ${fmt(y + ry * 2.35)} ${fmt(x)} ${fmt(y + ry * 2.35)} ${fmt(x + off(slip))} ${fmt(y + ry + off(slip))}`;
        const dBot = `M${fmt(x + off(slip))} ${fmt(y + h - ry + off(slip))} C${fmt(x)} ${fmt(y + h + ry * 0.4)} ${fmt(x + w)} ${fmt(y + h + ry * 0.4)} ${fmt(x + w + off(slip))} ${fmt(y + h - ry + off(slip))}`;
        addPath(dTop, color, sw, alpha, opts.dash);
        addPath(dBot, color, sw, alpha, opts.dash);
      }
      line(x, y + ry, x, y + h - ry, Object.assign({}, opts, { over: 1 }));
      line(x + w, y + ry, x + w, y + h - ry, Object.assign({}, opts, { over: 1 }));
    }

    function arrowHead(x1, y1, x2, y2, opts = {}) {
      const angle = Math.atan2(y2 - y1, x2 - x1);
      const size = opts.headSize || 11;
      const spread = 0.46;
      const ax = x2 - size * Math.cos(angle - spread);
      const ay = y2 - size * Math.sin(angle - spread);
      const bx = x2 - size * Math.cos(angle + spread);
      const by = y2 - size * Math.sin(angle + spread);
      const headOpts = Object.assign({}, opts, { over: 0, dash: undefined });
      line(ax, ay, x2, y2, headOpts);
      line(bx, by, x2, y2, headOpts);
    }

    function polyArrow(points, opts = {}) {
      for (let i = 0; i < points.length - 1; i++) {
        const [x1, y1] = points[i];
        const [x2, y2] = points[i + 1];
        line(x1, y1, x2, y2, Object.assign({}, opts, { over: 0 }));
      }
      if (points.length >= 2) {
        const [px, py] = points[points.length - 2];
        const [qx, qy] = points[points.length - 1];
        arrowHead(px, py, qx, qy, opts);
      }
    }

    function underline(x, y, w, opts = {}) {
      line(x, y, x + w, y, Object.assign({ over: 2, color: t.accent }, opts));
    }

    function curvedDashedArrow(x1, y1, x2, y2, opts = {}) {
      const color = opts.color || t.ink;
      const mx = (x1 + x2) / 2;
      const my = Math.min(y1, y2) - (opts.arc || 18);
      addPath(
        `M${fmt(x1)} ${fmt(y1)} Q${fmt(mx)} ${fmt(my)} ${fmt(x2)} ${fmt(y2)}`,
        color,
        1.6,
        0.82,
        '6 5'
      );
      arrowHead(mx, my, x2, y2, { color, headSize: 9, weightScale: 0.9, singlePass: true });
    }

    return {
      line,
      marker,
      hachure,
      rect,
      roundRect,
      diamond,
      cylinder,
      polyArrow,
      curvedDashedArrow,
      underline,
      toSVG: () => ink,
    };
  }

  function relBox(el, rootRect) {
    const r = el.getBoundingClientRect();
    return {
      x: r.left - rootRect.left,
      y: r.top - rootRect.top,
      w: r.width,
      h: r.height,
    };
  }

  function segIntersectsRect(x1, y1, x2, y2, box, pad = 2) {
    const left = box.x - pad;
    const right = box.x + box.w + pad;
    const top = box.y - pad;
    const bottom = box.y + box.h + pad;
    // Axis-aligned or general Liang-Barsky clip
    let t0 = 0;
    let t1 = 1;
    const dx = x2 - x1;
    const dy = y2 - y1;
    const checks = [
      [-dx, x1 - left],
      [dx, right - x1],
      [-dy, y1 - top],
      [dy, bottom - y1],
    ];
    for (const [p, q] of checks) {
      if (Math.abs(p) < 1e-6) {
        if (q < 0) return false;
      } else {
        const r = q / p;
        if (p < 0) {
          if (r > t1) return false;
          if (r > t0) t0 = r;
        } else {
          if (r < t0) return false;
          if (r < t1) t1 = r;
        }
      }
    }
    return t0 <= t1;
  }

  function segsOverlapCollinear(a, b, tol = 5) {
    // Check if two segments (orthogonal or slanted) run nearly on top of each other
    const aHoriz = Math.abs(a.y1 - a.y2) < 2;
    const bHoriz = Math.abs(b.y1 - b.y2) < 2;
    if (aHoriz && bHoriz && Math.abs(a.y1 - b.y1) <= tol) {
      const lo = Math.max(Math.min(a.x1, a.x2), Math.min(b.x1, b.x2));
      const hi = Math.min(Math.max(a.x1, a.x2), Math.max(b.x1, b.x2));
      return hi - lo > 12;
    }
    const aVert = Math.abs(a.x1 - a.x2) < 2;
    const bVert = Math.abs(b.x1 - b.x2) < 2;
    if (aVert && bVert && Math.abs(a.x1 - b.x1) <= tol) {
      const lo = Math.max(Math.min(a.y1, a.y2), Math.min(b.y1, b.y2));
      const hi = Math.min(Math.max(a.y1, a.y2), Math.max(b.y1, b.y2));
      return hi - lo > 12;
    }
    return false;
  }

  function drawCard(cardEl, cardIndex, config) {
    const svg = cardEl.querySelector('svg.sketch-layer');
    if (!svg) return { crossings: [], overlaps: [] };
    const rootRect = cardEl.getBoundingClientRect();
    const baseSeed = (config && config.seed) || 2026;
    const brush = createBrush(baseSeed + cardIndex * 997, config && config.theme);

    // 1. Standard sketched boxes, dividers, highlights, bars, tables
    const targets = cardEl.querySelectorAll('[data-sketch]');
    targets.forEach((el) => {
      if (el.offsetParent === null) return;
      const b = relBox(el, rootRect);
      if (b.w < 1 || b.h < 1) return;
      const kind = el.getAttribute('data-sketch');
      const hi = el.hasAttribute('data-highlight');
      const dashed = el.hasAttribute('data-dashed');
      const hach = el.hasAttribute('data-hachure');
      const dash = dashed ? '8 7' : undefined;
      const accent = el.hasAttribute('data-accent');
      const color = accent ? (config?.theme?.accent || '#C84B31') : undefined;

      if (kind === 'rect') brush.rect(b.x, b.y, b.w, b.h, { highlight: hi, dash, hachure: hach, color });
      else if (kind === 'round-rect') brush.roundRect(b.x, b.y, b.w, b.h, 14, { highlight: hi, dash, color });
      else if (kind === 'diamond') brush.diamond(b.x, b.y, b.w, b.h, { highlight: hi, dash, color });
      else if (kind === 'cylinder') brush.cylinder(b.x, b.y, b.w, b.h, { highlight: hi, dash, color });
      else if (kind === 'marker') brush.marker(b.x, b.y, b.w, b.h);
      else if (kind === 'divider') brush.line(b.x, b.y + b.h / 2, b.x + b.w, b.y + b.h / 2, { over: 3, dash });
      else if (kind === 'underline') brush.underline(b.x, b.y + b.h + 2, b.w);
      else if (kind === 'bar') {
        brush.rect(b.x, b.y, b.w, b.h, {
          highlight: hi,
          hachure: !hi,
          hachureColor: '#1D1D1B',
        });
      } else if (kind === 'table-box') {
        brush.rect(b.x, b.y, b.w, b.h, { over: 3 });
        const rows = el.querySelectorAll('tr');
        rows.forEach((tr, rIdx) => {
          const rb = relBox(tr, rootRect);
          if (tr.hasAttribute('data-highlight-row')) {
            brush.marker(rb.x + 2, rb.y + 2, rb.w - 4, rb.h - 4, { padX: 0, padY: 0 });
          }
          if (rIdx > 0) {
            brush.line(rb.x, rb.y, rb.x + rb.w, rb.y, {
              over: 1,
              weightScale: rIdx === 1 ? 1.0 : 0.65,
            });
          }
        });
      }
    });

    const crossings = [];
    const overlaps = [];

    // 2. Node graphs: measure real node boxes & draw connectors
    const graphBounds = [];
    cardEl.querySelectorAll('[data-diagram="node-graph"]').forEach((graphEl) => {
      const edgesRaw = graphEl.getAttribute('data-edges');
      if (!edgesRaw) return;
      const edges = JSON.parse(edgesRaw);

      // Compute exact bottom padding needed for feedback loops BEFORE measuring final positions
      const loopCount = edges.filter((e) => e.dashed).length;
      const desiredPadBottom = loopCount > 0 ? 40 + (loopCount - 1) * 16 + 4 : 10;
      graphEl.style.paddingBottom = `${desiredPadBottom}px`;

      const nodeMap = new Map();
      let maxContentY = 0;
      graphEl.querySelectorAll('[data-node-id]').forEach((nEl) => {
        const nb = relBox(nEl, rootRect);
        nodeMap.set(nEl.getAttribute('data-node-id'), nb);
        if (nb.y + nb.h > maxContentY) maxContentY = nb.y + nb.h;
      });

      const drawnSegments = [];
      const gutterSlots = new Map();
      let loopIdx = 0;

      edges.forEach((edge) => {
        const fromBox = nodeMap.get(edge.from);
        const toBox = nodeMap.get(edge.to);
        if (!fromBox || !toBox) return;

        const fromCx = fromBox.x + fromBox.w / 2;
        const fromCy = fromBox.y + fromBox.h / 2;
        const toCx = toBox.x + toBox.w / 2;
        const toCy = toBox.y + toBox.h / 2;
        const gap = 8;
        let pts;

        if (toBox.x > fromBox.x + fromBox.w + 4) {
          // Left-to-right flow
          const x1 = fromBox.x + fromBox.w + gap;
          const y1 = fromCy;
          const x2 = toBox.x - gap;
          const y2 = toCy;
          if (Math.abs(y1 - y2) < 8) {
            pts = [
              [x1, y1],
              [x2, y2],
            ];
          } else {
            const gutterKey = `${Math.round((x1 + x2) / 40)}`;
            const slot = gutterSlots.get(gutterKey) || 0;
            gutterSlots.set(gutterKey, slot + 1);
            const midX = (x1 + x2) / 2 + (slot % 2 === 0 ? 1 : -1) * Math.ceil(slot / 2) * 10;
            pts = [
              [x1, y1],
              [midX, y1],
              [midX, y2],
              [x2, y2],
            ];
          }
        } else if (toBox.y > fromBox.y + fromBox.h + 4) {
          // Top-to-bottom flow
          pts = [
            [fromCx, fromBox.y + fromBox.h + gap],
            [toCx, toBox.y - gap],
          ];
        } else {
          // Fallback reverse / upward feedback loop routed cleanly below nodes
          const x1 = fromCx;
          const y1 = fromBox.y + fromBox.h + gap;
          const x2 = toCx;
          const y2 = toBox.y + toBox.h + gap;
          const lowY = Math.max(y1, y2) + 32 + loopIdx * 16;
          loopIdx += 1;
          if (lowY > maxContentY) maxContentY = lowY;
          pts = [
            [x1, y1],
            [x1, lowY],
            [x2, lowY],
            [x2, y2],
          ];
        }

        brush.polyArrow(pts, { dash: edge.dashed ? '7 6' : undefined });

        // Edge label
        if (edge.label) {
          const midIdx = Math.floor((pts.length - 1) / 2);
          const lx = (pts[midIdx][0] + pts[midIdx + 1][0]) / 2;
          const ly = (pts[midIdx][1] + pts[midIdx + 1][1]) / 2 - 8;
          inkLabel(svg, lx, ly, edge.label);
        }

        // Record segments for QA
        for (let s = 0; s < pts.length - 1; s++) {
          const seg = {
            edge: `${edge.from}->${edge.to}`,
            from: edge.from,
            to: edge.to,
            x1: pts[s][0],
            y1: pts[s][1],
            x2: pts[s + 1][0],
            y2: pts[s + 1][1],
          };
          // Check crossing unrelated nodes
          for (const [nid, nbox] of nodeMap.entries()) {
            if (nid === edge.from || nid === edge.to) continue;
            if (segIntersectsRect(seg.x1, seg.y1, seg.x2, seg.y2, nbox, 2)) {
              crossings.push(`Edge ${seg.edge} crosses node "${nid}"`);
            }
          }
          // Check overlap with unrelated edges
          for (const prev of drawnSegments) {
            if (prev.from === seg.from && prev.to === seg.to) continue;
            if (prev.from === seg.from || prev.to === seg.to) continue;
            if (segsOverlapCollinear(prev, seg, 5)) {
              overlaps.push(`Edge ${seg.edge} overlaps edge ${prev.edge}`);
            }
          }
          drawnSegments.push(seg);
        }
      });

      const fig = graphEl.closest('figure.diagram-wrap');
      const cap = fig && fig.querySelector('figcaption.fig-caption');
      if (cap && maxContentY > 0) {
        const capTop = relBox(cap, rootRect).y;
        graphBounds.push({
          caption: cap.textContent.trim().slice(0, 18),
          gap: Math.round(capTop - maxContentY),
        });
      }
    });

    // 3. Sequence diagrams: vertical dashed lifelines + horizontal message arrows
    cardEl.querySelectorAll('[data-diagram="sequence"]').forEach((seqEl) => {
      const stepsRaw = seqEl.getAttribute('data-steps');
      if (!stepsRaw) return;
      const steps = JSON.parse(stepsRaw);
      const actorEls = [...seqEl.querySelectorAll('[data-actor-idx]')];
      const actorXs = actorEls.map((aEl) => {
        const ab = relBox(aEl, rootRect);
        return { cx: ab.x + ab.w / 2, bottom: ab.y + ab.h };
      });
      const seqBox = relBox(seqEl, rootRect);
      const lifeEndY = seqBox.y + seqBox.h - 8;

      actorXs.forEach((a) => {
        brush.line(a.cx, a.bottom + 6, a.cx, lifeEndY, {
          over: 0,
          dash: '6 7',
          weightScale: 0.7,
          singlePass: true,
        });
      });

      const stepEls = [...seqEl.querySelectorAll('[data-seq-step]')];
      steps.forEach((st, idx) => {
        const fromA = actorXs[st.from];
        const toA = actorXs[st.to];
        const rowEl = stepEls[idx];
        if (!fromA || !toA || !rowEl) return;
        const rb = relBox(rowEl, rootRect);
        const y = rb.y + rb.h - 4;
        const dir = toA.cx >= fromA.cx ? 1 : -1;
        brush.polyArrow(
          [
            [fromA.cx + dir * 6, y],
            [toA.cx - dir * 8, y],
          ],
          { dash: st.dashed ? '6 5' : undefined }
        );
      });
    });

    // 4. Mascot curved dashed pointer arrow toward highlighted text
    cardEl.querySelectorAll('.row-grid').forEach((row) => {
      const aside = row.querySelector('.margin-col[data-point-hl="true"]');
      if (!aside) return;
      const img = aside.querySelector('.mascot-img');
      if (!img || img.offsetParent === null) return;
      const hl = row.querySelector('.main-col mark.hl');
      if (!hl) return;

      const mBox = relBox(img, rootRect);
      const rects = [...hl.getClientRects()];
      if (!rects.length) return;
      // Pick the rightmost highlight rect (never a left-wrapped fragment that would cross prose text)
      let best = rects[0];
      for (const r of rects) {
        if (r.right > best.right + 4) {
          best = r;
        }
      }
      const startX = mBox.x - 10;
      const startY = mBox.y + mBox.h * 0.42;
      const endX = best.right - rootRect.left + 10;
      const endY = best.top - rootRect.top + best.height * 0.5;
      if (startX - endX > 18) {
        brush.curvedDashedArrow(startX, startY, endX, endY, { arc: 16 });
      }
    });

    svg.innerHTML = brush.toSVG();
    return { crossings, overlaps, graphBounds };
  }

  function inkLabel(svg, x, y, text) {
    // Labels for node-graph edges are placed as sibling HTML spans when needed;
    // keep SVG clean for stroke paths.
    const parent = svg.parentElement;
    if (!parent) return;
    let layer = parent.querySelector('.edge-label-layer');
    if (!layer) {
      layer = document.createElement('div');
      layer.className = 'edge-label-layer';
      parent.appendChild(layer);
    }
    const span = document.createElement('span');
    span.className = 'edge-label';
    span.style.left = `${x}px`;
    span.style.top = `${y}px`;
    span.textContent = text;
    layer.appendChild(span);
  }

  function renderAllCards() {
    const config = global.__SKETCH_CONFIG__ || {};
    const cards = [...document.querySelectorAll('.card')];
    const qaPerCard = [];
    cards.forEach((cardEl, idx) => {
      const oldLabels = cardEl.querySelector('.edge-label-layer');
      if (oldLabels) oldLabels.remove();
      const geom = drawCard(cardEl, idx, config);
      qaPerCard.push(geom);
    });
    global.__SKETCH_GEOM_QA__ = qaPerCard;
  }

  function runSketchQA() {
    const cards = [...document.querySelectorAll('.card')];
    const geomQA = global.__SKETCH_GEOM_QA__ || [];
    const results = [];

    // Punctuation kerning probe (checks Chromium double-kerning bug on "），" and "：「")
    const probeHost = document.createElement('div');
    probeHost.style.cssText =
      'position:fixed;left:-9999px;top:0;font:24px "Kaiti SC",KaiTi,"STKaiti",serif;white-space:nowrap;';
    probeHost.innerHTML =
      '<span id="p-em">永</span><span id="p-comma">），</span><span id="p-colon">：「</span>';
    document.body.appendChild(probeHost);
    const emW = probeHost.querySelector('#p-em').getBoundingClientRect().width || 24;
    const commaRatio = probeHost.querySelector('#p-comma').getBoundingClientRect().width / emW;
    const colonRatio = probeHost.querySelector('#p-colon').getBoundingClientRect().width / emW;
    probeHost.remove();

    const globalWarnings = [];
    if (commaRatio < 1.15) {
      globalWarnings.push(
        `Punctuation kerning warning: "），" width is ${commaRatio.toFixed(2)}em (< 1.15em). Check Playwright/Chromium version.`
      );
    }
    if (colonRatio < 1.15) {
      globalWarnings.push(
        `Punctuation kerning warning: "：「" width is ${colonRatio.toFixed(2)}em (< 1.15em). Check Playwright/Chromium version.`
      );
    }

    cards.forEach((cardEl, idx) => {
      const errors = [];
      const warnings = [];
      const kind = cardEl.getAttribute('data-kind') || 'content';
      const cardRect = cardEl.getBoundingClientRect();

      // 1. Page overflow check (card container + .card-body + real child bounds vs footer)
      const overflowY = Math.ceil(cardEl.scrollHeight - cardEl.clientHeight);
      const overflowX = Math.ceil(cardEl.scrollWidth - cardEl.clientWidth);
      const bodyEl = cardEl.querySelector('.card-body');
      const footerEl = cardEl.querySelector('.card-footer');
      const bodyOverflowY = bodyEl ? Math.ceil(bodyEl.scrollHeight - bodyEl.clientHeight) : 0;
      const maxVertOverflow = Math.max(overflowY, bodyOverflowY);
      if (maxVertOverflow > 3) {
        errors.push(`Page overflows vertically by +${maxVertOverflow}px`);
      } else if (bodyEl && footerEl) {
        const footerTop = footerEl.getBoundingClientRect().top;
        const visibleChildren = [...bodyEl.children].filter((c) => c.offsetParent !== null);
        if (visibleChildren.length > 0) {
          const lastBottom = visibleChildren[visibleChildren.length - 1].getBoundingClientRect().bottom;
          if (lastBottom > footerTop - 4) {
            errors.push(`Page overflows vertically into footer by +${Math.ceil(lastBottom - footerTop + 4)}px`);
          }
        }
      }
      if (overflowX > 3) errors.push(`Page overflows horizontally by +${overflowX}px`);

      // 2. Page underfill / empty & internal void gap check (applies to cover AND content)
      if (bodyEl) {
        const bodyText = bodyEl.innerText.trim();
        if (bodyText.length < 10) {
          errors.push(`Page has almost no content (${bodyText.length} chars)`);
        } else {
          const children = [...bodyEl.children].filter((c) => c.offsetParent !== null);
          if (children.length > 0) {
            const availH = Math.max(1, bodyEl.clientHeight);
            const sumChildH = children.reduce((acc, c) => acc + c.getBoundingClientRect().height, 0);
            const naturalGaps = Math.max(0, children.length - 1) * 20;
            const filledRatio = (sumChildH + naturalGaps) / availH;
            if (filledRatio < 0.7) {
              errors.push(
                `Page is too sparse (content fills only ${Math.round(filledRatio * 100)}% of body height, target >= 70%)`
              );
            }
            for (let ci = 0; ci < children.length - 1; ci++) {
              const gap =
                children[ci + 1].getBoundingClientRect().top -
                children[ci].getBoundingClientRect().bottom;
              if (gap > 85) {
                errors.push(
                  `Large blank void (${Math.round(gap)}px) between block #${ci + 1} and #${ci + 2}`
                );
              }
            }
            const bottomAnchor = cardEl.querySelector('.takeaway-box') || footerEl;
            if (bottomAnchor) {
              const lastBottom = children[children.length - 1].getBoundingClientRect().bottom;
              const bottomGap = bottomAnchor.getBoundingClientRect().top - lastBottom;
              if (bottomGap > 70) {
                errors.push(
                  `Unnecessary blank space (${Math.round(bottomGap)}px) above bottom takeaway/footer`
                );
              }
            }
          }
        }
      }

      // 3. Direct text/code overflow check (measures Range rects, immune to display:contents)
      const textContainers = cardEl.querySelectorAll(
        'p, li, pre, code, td, th, .node-box, .box-col, .margin-note'
      );
      textContainers.forEach((el) => {
        if (el.offsetParent === null) return;
        const r = el.getBoundingClientRect();
        if (r.right > cardRect.right - 8) {
          errors.push(
            `Element "${el.textContent.trim().slice(0, 18)}" extends past right card edge (+${Math.round(r.right - (cardRect.right - 8))}px)`
          );
        }
        if (el.scrollWidth > el.clientWidth + 4) {
          errors.push(
            `Text/code overflows container "${el.textContent.trim().slice(0, 18)}" (+${Math.round(el.scrollWidth - el.clientWidth)}px)`
          );
        }
      });

      // 4. Empty margin-note spacing check
      cardEl.querySelectorAll('.margin-note').forEach((mn) => {
        if (!mn.textContent.trim() && mn.getBoundingClientRect().height > 0) {
          errors.push('Empty .margin-note container is still occupying layout height (missing display:none)');
        }
      });

      // 5. Connector crossing, overlap & caption distance check
      const g = geomQA[idx] || { crossings: [], overlaps: [], graphBounds: [] };
      g.crossings.forEach((msg) => errors.push(msg));
      g.overlaps.forEach((msg) => errors.push(msg));
      (g.graphBounds || []).forEach(({ caption, gap }) => {
        if (gap < 8) {
          errors.push(`Caption "${caption}" is too close to diagram (${gap}px, min 8px)`);
        } else if (gap > 26) {
          errors.push(`Caption "${caption}" is too far from diagram (${gap}px, max 26px)`);
        }
      });

      results.push({
        page: idx + 1,
        kind,
        errors,
        warnings,
      });
    });

    return {
      punctuationProbe: {
        commaRatio: Number(commaRatio.toFixed(2)),
        colonRatio: Number(colonRatio.toFixed(2)),
      },
      globalWarnings,
      pages: results,
      passed: results.every((r) => r.errors.length === 0),
    };
  }

  let debounceTimer = null;
  function scheduleRedraw() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(renderAllCards, 60);
  }

  global.SketchEngine = {
    createBrush,
    renderAllCards,
    runSketchQA,
  };

  if (typeof document !== 'undefined') {
    document.fonts.ready.then(() => {
      renderAllCards();
    });
    document.addEventListener('input', scheduleRedraw);
    window.addEventListener('resize', scheduleRedraw);
  }
})(window);
