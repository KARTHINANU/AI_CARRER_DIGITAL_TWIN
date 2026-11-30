import re

def patch_main_html():
    with open("main.html", "r", encoding="utf-8") as f:
        html = f.read()
        
    # 1. Add Sidebar Link
    sidebar_link = """
        <a href="#" class="side-link" onclick="goPage('role-readiness')">
          <svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/></svg>
          Role Readiness
        </a>
"""
    if "goPage('role-readiness')" not in html:
        # Find where to insert it, maybe after overview or profile
        html = html.replace(
            '<a href="#" class="side-link" onclick="goPage(\'cri\')">',
            sidebar_link + '        <a href="#" class="side-link" onclick="goPage(\'cri\')">'
        )
        
    # 2. Add Page container
    page_html = """
      <!-- ROLE READINESS PAGE -->
      <div id="page-role-readiness" class="page">
        <div class="page-head">
          <div class="eyebrow2">Skill Gap Engine</div>
          <h1>Role Readiness</h1>
          <p>Compare your current evidence against the official benchmark requirements for your target role.</p>
        </div>
        
        <div class="card" id="readiness-state-missing" style="display:none;">
          <div class="empty-state">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <h3>No Target Role Selected</h3>
            <p>Please update your target domain and role in your profile to view your readiness benchmark.</p>
            <button class="btn btn-primary mt-3" onclick="goPage('profile')">Go to Profile</button>
          </div>
        </div>
        
        <div id="readiness-content" style="display:none;">
          <div class="grid-3" style="margin-bottom:20px;">
            <div class="card" style="margin-bottom:0;">
              <p style="font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin:0 0 4px;">Target Role</p>
              <h3 style="margin:0;font-size:18px;" id="readiness-role-name">-</h3>
            </div>
            <div class="card" style="margin-bottom:0;">
              <p style="font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin:0 0 4px;">Total Requirements</p>
              <h3 style="margin:0;font-size:18px;" id="readiness-total-reqs">-</h3>
            </div>
            <div class="card" style="margin-bottom:0;">
              <p style="font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin:0 0 4px;">High Priority Gaps</p>
              <h3 style="margin:0;font-size:18px;color:var(--red);" id="readiness-high-gaps">-</h3>
            </div>
          </div>
          
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;">
            <h3 style="margin:0;">Detailed Skill Analysis</h3>
            <button class="btn btn-primary" onclick="loadRoleReadiness()">Refresh Engine</button>
          </div>
          
          <div id="readiness-skills-list" style="display:flex;flex-direction:column;gap:12px;">
            <!-- Gaps injected here -->
          </div>
        </div>
      </div>
"""
    if 'id="page-role-readiness"' not in html:
        html = html.replace('<!-- PAGES -->', '<!-- PAGES -->\n' + page_html)
        
    # 3. Add JS Logic
    js_logic = """
async function loadRoleReadiness() {
    const missingEl = document.getElementById('readiness-state-missing');
    const contentEl = document.getElementById('readiness-content');
    
    if (!twin.profile || !twin.profile.domain || !twin.profile.role) {
        missingEl.style.display = 'block';
        contentEl.style.display = 'none';
        return;
    }
    
    missingEl.style.display = 'none';
    contentEl.style.display = 'block';
    
    const token = localStorage.getItem("access_token");
    if (!token) return;
    
    document.getElementById('readiness-role-name').textContent = twin.profile.role;
    const listEl = document.getElementById('readiness-skills-list');
    listEl.innerHTML = '<div style="padding:20px;text-align:center;color:var(--muted);">Running Gap Engine...</div>';
    
    try {
        const data = await apiFetch(`${API_BASE_URL}/skill-gaps?target_domain=${encodeURIComponent(twin.profile.domain)}&target_role=${encodeURIComponent(twin.profile.role)}`, {
            headers: { "Authorization": "Bearer " + token }
        });
        
        document.getElementById('readiness-total-reqs').textContent = data.total_required_skills;
        document.getElementById('readiness-high-gaps').textContent = data.high_priority_gaps;
        
        if (!data.gaps || data.gaps.length === 0) {
            listEl.innerHTML = '<div style="padding:20px;text-align:center;color:var(--muted);">No benchmark data available for this role yet.</div>';
            return;
        }
        
        listEl.innerHTML = '';
        data.gaps.forEach(gap => {
            const card = document.createElement('div');
            card.className = 'card';
            card.style.marginBottom = '0';
            
            let badgeColor = 'var(--muted)';
            let badgeBg = 'var(--line-soft)';
            if (gap.gap_type === 'MATCHED') {
                badgeColor = 'var(--cyan)';
                badgeBg = 'var(--cyan-dim)';
            } else if (gap.severity === 'HIGH') {
                badgeColor = 'var(--red)';
                badgeBg = 'var(--red-dim)';
            } else if (gap.severity === 'MEDIUM') {
                badgeColor = 'var(--amber)';
                badgeBg = 'var(--amber-dim)';
            }
            
            card.innerHTML = `
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                        <h4 style="margin:0 0 4px;font-size:16px;">${gap.skill_name} <span style="font-size:11px;font-weight:500;padding:2px 6px;border-radius:4px;background:var(--line-soft);color:var(--muted);margin-left:8px;">${gap.benchmark_type.toUpperCase()} BENCHMARK</span></h4>
                        <p style="margin:0;font-size:13px;color:var(--muted);">${gap.explanation}</p>
                    </div>
                    <div style="font-size:11px;font-family:'IBM Plex Mono',monospace;padding:4px 8px;border-radius:4px;background:${badgeBg};color:${badgeColor};font-weight:600;white-space:nowrap;">
                        ${gap.gap_type.replace(/_/g, ' ')}
                    </div>
                </div>
                <div style="margin-top:12px;padding-top:12px;border-top:1px solid var(--line-soft);display:flex;gap:24px;font-size:12px;">
                    <div><span style="color:var(--muted);">Source:</span> ${gap.benchmark_source} ${gap.benchmark_source_version}</div>
                    <div><span style="color:var(--muted);">Evidence:</span> ${gap.evidence_present ? gap.evidence_sources.join(', ') : 'None'}</div>
                    ${gap.benchmark_type === 'numeric' ? `<div><span style="color:var(--muted);">Req Level:</span> ${gap.required_level?.toFixed(1) || 'N/A'}</div>` : ''}
                </div>
            `;
            listEl.appendChild(card);
        });
        
    } catch(err) {
        listEl.innerHTML = `<div style="padding:20px;text-align:center;color:var(--red);">Error loading readiness data: ${err.message}</div>`;
    }
}
"""
    if "loadRoleReadiness()" not in html:
        # Hook it into goPage and initialize it
        html = html.replace('function goPage(pageId){', 'function goPage(pageId){\n  if(pageId === "role-readiness") loadRoleReadiness();')
        html = html.replace('// Initialization', js_logic + '\n// Initialization')

    with open("main.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Patched main.html with Role Readiness UI")

if __name__ == "__main__":
    patch_main_html()
