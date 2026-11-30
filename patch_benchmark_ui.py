import re

def main():
    with open("main.html", "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Add the container for benchmark details
    old_gauge_wrap = """<div class="gauge-wrap">
              <svg id="gauge-svg" width="200" height="200" viewBox="0 0 200 200"></svg>
              <div class="gauge-legend" id="gauge-legend"></div>
            </div>"""
    
    new_gauge_wrap = """<div class="gauge-wrap" style="align-items: flex-start;">
              <div style="flex-shrink:0;">
                <svg id="gauge-svg" width="200" height="200" viewBox="0 0 200 200"></svg>
              </div>
              <div style="display:flex; flex-direction:column; flex:1; min-width:240px;">
                <div class="gauge-legend" id="gauge-legend" style="flex:none;"></div>
                <div class="gauge-legend" id="benchmark-legend" style="flex:none; margin-top:24px; border-top:1px solid var(--line-soft); padding-top:24px;"></div>
              </div>
            </div>"""
    
    if "benchmark-legend" not in html:
        html = html.replace(old_gauge_wrap, new_gauge_wrap)

    # 2. Add the JS fetch and render logic inside renderCRI()
    # It should happen after drawGauge(cri);
    
    fetch_logic = """
  // Gauge
  drawGauge(cri);

  // Fetch and display Role Readiness Benchmark
  try {
    const token = localStorage.getItem("access_token");
    if(token && twin.profile && twin.profile.domain && twin.profile.role) {
      const gapRes = await apiFetch(API_BASE_URL + `/skill-gaps?target_domain=${encodeURIComponent(twin.profile.domain)}&target_role=${encodeURIComponent(twin.profile.role)}`, {
        headers: { "Authorization": "Bearer " + token }
      });
      
      const bParts = [
        { color: '#45D8C0', label: 'Target Role', val: gapRes.target_role, desc: 'The specific role evaluated for these skill gaps.' },
        { color: '#F2A93B', label: 'Benchmark Sources', val: gapRes.benchmark_sources.length ? gapRes.benchmark_sources.join(', ') : 'None', desc: 'Official occupational data sources used for comparison (O*NET, ESCO).' },
        { color: '#7C9CF2', label: 'Total Required Skills', val: gapRes.total_required_skills, desc: 'Total number of skills defined by the benchmark for this role.' },
        { color: '#F2545B', label: 'High Priority Gaps', val: gapRes.high_priority_gaps, desc: 'Critical skills where you have zero or insufficient evidence.' }
      ];
      
      document.getElementById('benchmark-legend').innerHTML = `<h4 style="margin:0 0 16px; font-size:14px; font-weight:600; text-transform:uppercase; color:var(--muted); letter-spacing:0.5px;">Role Readiness Benchmark</h4>` + bParts.map(p=>`
      <div class="legend-row" style="flex-wrap: wrap; margin-bottom: 8px;">
        <div style="display:flex; width:100%; align-items:center;">
          <span class="legend-swatch" style="background:${p.color}"></span>
          <span class="legend-label" style="font-weight:600;">${p.label}</span>
          <span class="legend-val mono">${p.val}</span>
        </div>
        <div style="width:100%; font-size:12px; color:var(--muted); padding-left:18px; margin-top:2px;">
          ${p.desc}
        </div>
      </div>
      `).join('');
    } else {
      document.getElementById('benchmark-legend').innerHTML = '<p style="color:var(--muted);font-size:13px;">Set your target domain and role in your profile to view role readiness benchmarks.</p>';
    }
  } catch(e) {
    console.error("Error fetching skill gaps for benchmark details", e);
    document.getElementById('benchmark-legend').innerHTML = '<p style="color:var(--red);font-size:13px;">Error loading benchmark data.</p>';
  }
"""
    if "benchmark-legend" not in html or "Role Readiness Benchmark" not in html:
        # replace the original drawGauge call
        html = html.replace("  // Gauge\n  drawGauge(cri);", fetch_logic)

    with open("main.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Patched main.html with benchmark details successfully.")

if __name__ == "__main__":
    main()
