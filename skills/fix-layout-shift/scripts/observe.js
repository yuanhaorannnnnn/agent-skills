// Inject before navigation, once per document. Do not collect text or form values.
(() => {
  if (window !== window.top || window.__uiShiftProbe) return;
  const supported = !!window.PerformanceObserver?.supportedEntryTypes?.includes("layout-shift");
  const shifts = [];
  let flowStart = Infinity;
  const box = r => r && [r.x, r.y, r.width, r.height];
  function describe(node) {
    const el = node?.nodeType === 1 ? node : node?.parentElement;
    const path = [];
    for (let p = el; p && path.length < 4; p = p.parentElement) {
      const index = p.parentElement ? Array.prototype.indexOf.call(p.parentElement.children, p) + 1 : 1;
      path.unshift(p.localName + ":nth-child(" + index + ")");
    }
    return {
      path: path.join(" > "),
      interactive: !!el?.closest("a[href],button,input,select,textarea,[role=button],[role=tab]")
    };
  }
  function collect(entries) {
    for (const e of entries) {
      shifts.push({
        time: e.startTime, score: e.value, recentInput: e.hadRecentInput,
        phase: e.startTime < flowStart ? "load" : "flow",
        sources: Array.from(e.sources || [], s => ({
          ...describe(s.node), from: box(s.previousRect), to: box(s.currentRect)
        }))
      });
    }
  }
  const observer = supported ? new PerformanceObserver(list => collect(list.getEntries())) : null;
  observer?.observe({ type: "layout-shift", buffered: true });
  window.__uiShiftProbe = {
    startFlow() { flowStart = Math.min(flowStart, performance.now()); },
    snapshot() {
      if (!observer) return { supported: false, maxWindowScore: null, shifts: [] };
      collect(observer.takeRecords());
      let start = -Infinity, last = -Infinity, sum = 0, maxWindowScore = 0;
      for (const { time, score, recentInput } of shifts) {
        if (recentInput) continue;
        if (time - last >= 1000 || time - start >= 5000) {
          start = time;
          sum = 0;
        }
        sum += score;
        last = time;
        maxWindowScore = Math.max(maxWindowScore, sum);
      }
      return { supported, maxWindowScore, shifts: shifts.slice() };
    }
  };
})();
