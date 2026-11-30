
/* ============================================================
   MOCK "BACKEND" NOTE
   This is a self-contained frontend prototype. Resume parsing,
   coding execution and video/speech analysis are simulated on
   the client so the full product flow can be demoed end-to-end.
   Wire the real pipeline (FastAPI + PyMuPDF/spaCy + LLM, Judge0,
   Whisper) behind the functions marked MOCK below.
   ============================================================ */

const DOMAINS = {
  "Software Development": {
    roles: ["Software Engineer","Software Developer","Application Developer"],
    assessment: "coding",
    skills: [["Java/Python",5],["DSA",5],["OOP",4],["DBMS",4],["SQL",4],["Git",4],["REST APIs",3],["System Design",3],["Communication",3]]
  },
  "Full-Stack Development": {
    roles: ["Full-Stack Developer","Web Developer","MERN Developer"],
    assessment: "coding",
    skills: [["JavaScript",5],["React",4],["Node.js",4],["HTML/CSS",4],["SQL",3],["REST APIs",4],["Git",4],["DSA",3],["Communication",3]]
  },
  "Backend Development": {
    roles: ["Backend Developer","API Developer","Java Developer"],
    assessment: "coding",
    skills: [["Java/Python/Node.js",5],["DSA",4],["DBMS",5],["SQL",5],["REST APIs",5],["System Design",4],["Git",3],["Communication",3]]
  },
  "Frontend Development": {
    roles: ["Frontend Developer","UI Developer","React Developer"],
    assessment: "coding",
    skills: [["JavaScript",5],["React",5],["HTML/CSS",5],["TypeScript",3],["Responsive Design",4],["Git",3],["DSA",2],["Communication",3]]
  },
  "Data Analytics": {
    roles: ["Data Analyst","Business Analyst","BI Analyst"],
    assessment: "sql",
    skills: [["SQL",5],["Excel",4],["Python",4],["Statistics",5],["Power BI",4],["Data Visualization",4],["Communication",4]]
  },
  "Data Science": {
    roles: ["Data Scientist","Applied Scientist","Data Science Associate"],
    assessment: "coding",
    skills: [["Python",5],["Statistics",5],["Machine Learning",5],["SQL",4],["Data Visualization",4],["Deep Learning",3],["Communication",4]]
  },
  "AI / Machine Learning": {
    roles: ["AI Engineer","ML Engineer","Machine Learning Associate"],
    assessment: "coding",
    skills: [["Python",5],["Machine Learning",5],["Deep Learning",5],["TensorFlow/PyTorch",5],["SQL",3],["DSA",4],["Docker",3],["Cloud",3],["Communication",4]]
  },
  "Generative AI / NLP": {
    roles: ["GenAI Engineer","NLP Engineer","LLM Engineer"],
    assessment: "coding",
    skills: [["Python",5],["NLP",5],["Transformers",5],["LLM APIs",4],["Prompt Engineering",4],["Deep Learning",4],["Vector Databases",3],["Communication",4]]
  },
  "Data Engineering / Big Data": {
    roles: ["Data Engineer","Big Data Engineer","ETL Developer"],
    assessment: "sql",
    skills: [["SQL",5],["Python",4],["ETL Pipelines",5],["Spark",4],["Data Warehousing",4],["Cloud",3],["Airflow",3],["Communication",3]]
  },
  "Cloud Computing": {
    roles: ["Cloud Engineer","Cloud Developer","Cloud Support Engineer"],
    assessment: "quiz",
    skills: [["AWS/Azure/GCP",5],["Networking Basics",4],["Linux",4],["IAM & Security",4],["Cloud Storage",3],["Scripting",3],["Communication",4]]
  },
  "DevOps / SRE": {
    roles: ["DevOps Engineer","Site Reliability Engineer","DevOps Associate"],
    assessment: "quiz",
    skills: [["CI/CD",5],["Docker",5],["Kubernetes",4],["Linux",4],["Scripting",4],["Cloud",4],["Monitoring Tools",3],["Communication",3]]
  },
  "Cybersecurity": {
    roles: ["Cybersecurity Analyst","Security Engineer","SOC Analyst"],
    assessment: "quiz",
    skills: [["Network Security",5],["SIEM Tools",4],["Vulnerability Assessment",5],["Linux",3],["Cryptography Basics",3],["Incident Response",4],["Communication",4]]
  },
  "Testing / QA": {
    roles: ["QA Engineer","Automation Test Engineer","SDET"],
    assessment: "coding",
    skills: [["Manual Testing",4],["Selenium/Automation",5],["Java/Python",4],["API Testing",4],["Test Case Design",4],["SQL",3],["Communication",3]]
  },
  "Networking / Infrastructure": {
    roles: ["Network Engineer","System Engineer","Infrastructure Engineer"],
    assessment: "quiz",
    skills: [["Networking Protocols",5],["Routing & Switching",5],["Linux/Windows Admin",4],["Cloud",3],["Security Basics",3],["Troubleshooting",4],["Communication",3]]
  },
  "Consulting / Product / Business Technology": {
    roles: ["Technology Consultant","Product Analyst","Business Consultant"],
    assessment: "quiz",
    skills: [["Business Analysis",5],["SQL",3],["Communication",5],["Stakeholder Management",4],["Problem Solving",5],["Presentation Skills",4],["Product Sense",3]]
  }
};
const ASSESSMENT_LABEL = {coding:"DSA-style coding round", sql:"SQL assessment", quiz:"technical MCQ quiz"};

// State 
const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

function getReadableErrorMessage(errorData, fallback = "Something went wrong. Please try again.") {
    if (!errorData) return fallback;
    if (typeof errorData === "string") return errorData;
    if (Array.isArray(errorData)) {
        return errorData
            .map(item => getReadableErrorMessage(item, ""))
            .filter(Boolean)
            .join(", ") || fallback;
    }
    if (typeof errorData === "object") {
        if (Array.isArray(errorData.detail)) {
            return errorData.detail.map(item => {
                if (typeof item === "string") return item;
                if (item && typeof item === "object") {
                    const message = item.msg || item.message;
                    const location = Array.isArray(item.loc) ? item.loc.filter(Boolean).join(" → ") : "";
                    if (message && location) return `${location}: ${message}`;
                    return message || JSON.stringify(item);
                }
                return String(item);
            }).join(", ");
        }
        if (typeof errorData.detail === "string") return errorData.detail;
        if (typeof errorData.message === "string") return errorData.message;
        if (typeof errorData.error === "string") return errorData.error;
        if (errorData.error && typeof errorData.error === "object") return getReadableErrorMessage(errorData.error, fallback);
        try { return JSON.stringify(errorData); } catch { return fallback; }
    }
    return String(errorData);
}

async function apiFetch(url, options = {}) {
    let response;
    try {
        response = await fetch(url, options);
    } catch (e) {
        throw new Error("Network error. Please try again.");
    }
    let data;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        try { data = await response.json(); } catch { data = null; }
    } else {
        try { data = await response.text(); } catch { data = null; }
    }
    if (!response.ok) {
        let fallback = `Request failed (${response.status})`;
        if (response.status === 401) fallback = "Session expired or invalid credentials.";
        if (response.status === 500) fallback = "Server error. Please try again later.";
        const message = getReadableErrorMessage(data, fallback);
        const err = new Error(message);
        err.status = response.status;
        err.data = data;
        throw err;
    }
    return data;
}

let users = {}; // kept for fallback or non-auth data if needed, but not used for auth now
let session = null;
let twin = {
  profile: null,
  resume: null,
  coding: null,   
  interview: null 
};

document.addEventListener("DOMContentLoaded", async () => {
  const token = localStorage.getItem("access_token");
  if (token) {
    try {
      const user = await apiFetch(API_BASE_URL + "/auth/me", { headers: { "Authorization": "Bearer " + token } });
        enterApp(user.name);
    } catch(err) { localStorage.removeItem("access_token"); console.error(err); }
  }
});

//  View switching 
function showView(id){
  document.getElementById('view-landing').classList.add('hidden');
  document.getElementById('view-auth').classList.add('hidden');
  document.getElementById('view-app').classList.add('hidden');
  document.getElementById('view-'+id).classList.remove('hidden');
  window.scrollTo(0,0);
}
function openAuth(mode){ showView('auth'); switchAuthTab(mode); }
function switchAuthTab(mode){
  document.getElementById('tab-signup').classList.toggle('active', mode==='signup');
  document.getElementById('tab-login').classList.toggle('active', mode==='login');
  document.getElementById('form-signup').classList.toggle('hidden', mode!=='signup');
  document.getElementById('form-login').classList.toggle('hidden', mode!=='login');
  document.getElementById('auth-error').classList.add('hidden');
}
function showAuthError(msg){
  const el = document.getElementById('auth-error');
  el.textContent = msg; el.classList.remove('hidden');
}
async function handleSignup(e){
  e.preventDefault();
  const name = document.getElementById('su-name').value.trim();
  const email = document.getElementById('su-email').value.trim().toLowerCase();
  const password = document.getElementById('su-password').value;
  
  try {
    await apiFetch(API_BASE_URL + "/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password })
    });
    
    // On success, transition to login
    switchAuthTab('login');
    document.getElementById('li-email').value = email;
    showAuthError('Account created successfully! Please log in.');
    // Change error styling to success momentarily
    const el = document.getElementById('auth-error');
    el.style.backgroundColor = 'var(--cyan-dim)';
    el.style.borderColor = 'var(--cyan)';
    el.style.color = 'var(--cyan)';
    setTimeout(() => {
        el.style.backgroundColor = '';
        el.style.borderColor = '';
        el.style.color = '';
    }, 5000);

  } catch (err) {
    showAuthError(err.message || 'Network error. Please try again.');
  }
  return false;
}

async function handleLogin(e){
  e.preventDefault();
  const email = document.getElementById('li-email').value.trim().toLowerCase();
  const password = document.getElementById('li-password').value;
  
  try {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);
    
    const data = await apiFetch(API_BASE_URL + "/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: params
    });
    
    localStorage.setItem("access_token", data.access_token);
    
    // Fetch user details
    const user = await apiFetch(API_BASE_URL + "/auth/me", {
      headers: { "Authorization": "Bearer " + data.access_token }
    });
    
    enterApp(user.name);
  } catch (err) {
    showAuthError(err.message || 'Network error. Please try again.');
  }
  return false;
}

function logout(){
  localStorage.removeItem("access_token");
  session = null;
  twin = {profile:null, resume:null, coding:null, interview:null};
  history = [];
  showView('landing');
}
async function loadProfile() {
  const token = localStorage.getItem("access_token");
  if (!token) return;
  try {
    try {
      const data = await apiFetch(API_BASE_URL + "/profile", {
        headers: { "Authorization": "Bearer " + token }
      });
      const userName = document.getElementById('side-name').textContent;
      twin.profile = {
        name: userName,
        degree: data.degree,
        branch: data.branch,
        cgpa: data.cgpa,
        gradYear: data.graduation_year,
        domain: data.target_domain,
        role: data.target_role
      };
      document.getElementById('side-role').textContent = data.target_role || 'Not set';
    } catch (err) {
      if (err.status === 404) {
        twin.profile = null;
      } else {
        throw err;
      }
    }
  } catch(err) {
    console.error("Profile load error:", err);
  }
}

async function enterApp(name){
  document.getElementById('side-name').textContent = name;
  document.getElementById('side-avatar').textContent = name.trim().charAt(0).toUpperCase() || '?';
  document.getElementById('overview-hello').textContent = 'Welcome back, ' + name.split(' ')[0];
  document.getElementById('p-name').value = name;
  
  await loadProfile();
  await loadResumes();
  
  populateDomainSelect();
  showView('app');
  goPage('overview');
  refreshSidebarBadges();
}

async function loadResumes() {
  const token = localStorage.getItem("access_token");
  if (!token) return;
  try {
    const data = await apiFetch(API_BASE_URL + "/resumes", {
      headers: { "Authorization": "Bearer " + token }
    });
    if (data && data.length > 0) {
      data.sort((a,b) => new Date(b.uploaded_at) - new Date(a.uploaded_at));
      populateResumeFromBackend(data[0]);
    }
  } catch(err) {
    console.error("Resumes load error:", err);
  }
}

function goPage(id){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.side-link').forEach(l=>l.classList.remove('active'));
  document.getElementById('page-'+id).classList.add('active');
  const link = document.querySelector('.side-link[data-page="'+id+'"]');
  if(link) link.classList.add('active');
  if(id==='overview') renderOverview();
  if(id==='cri') renderCRI();
  if(id==='profile') prefillProfile();
  if(id==='coding') renderAssessmentPage();
  if(id==='history') renderHistory();
  window.scrollTo(0,0);
  return false;
}


let domainChangeGuard = false; 
let history = []; 

function populateDomainSelect(){
  const sel = document.getElementById('p-domain');
  sel.innerHTML = '<option value="">Select domain</option>' + Object.keys(DOMAINS).map(d=>`<option value="${d}">${d}</option>`).join('');
}
function populateRolesForDomain(domain){
  const roleSel = document.getElementById('p-role');
  if(!domain || !DOMAINS[domain]){
    roleSel.innerHTML = '<option value="">Select a domain first</option>';
    return;
  }
  roleSel.innerHTML = '<option value="">Select role</option>' + DOMAINS[domain].roles.map(r=>`<option value="${r}">${r}</option>`).join('');
}
function updateRoleHint(){
  const domain = document.getElementById('p-domain').value;
  const hint = document.getElementById('role-hint');
  if(!domain || !DOMAINS[domain]){ hint.textContent=''; return; }
  const d = DOMAINS[domain];
  hint.textContent = `Assessed via a ${ASSESSMENT_LABEL[d.assessment]}. Key skills evaluated: ${d.skills.map(s=>s[0]).join(', ')}`;
}


function onDomainChange(){
  const domainSel = document.getElementById('p-domain');
  const newDomain = domainSel.value;

  if(!domainChangeGuard && twin.profile && twin.profile.domain && newDomain && newDomain !== twin.profile.domain){
    const hasProgress = !!(twin.resume || twin.coding || twin.interview);
    if(hasProgress){
      const ok = confirm(
        "Changing your target domain changes the skills you're evaluated on and the assessment type (coding / SQL / quiz).\n\n" +
        "This will reset your Resume, Coding/SQL/Quiz, Interview and CRI progress for this cycle. Your previous result will be saved to History.\n\n" +
        "Continue?"
      );
      if(!ok){
        domainSel.value = twin.profile.domain;
        populateRolesForDomain(twin.profile.domain);
        document.getElementById('p-role').value = twin.profile.role;
        updateRoleHint();
        return;
      }
      snapshotToHistory('Target domain changed: ' + twin.profile.domain + ' → ' + newDomain);
      resetDownstreamProgress();
    }
  }

  populateRolesForDomain(newDomain);
  updateRoleHint();
}


function resetDownstreamProgress(){
  twin.resume = null;
  twin.coding = null;
  twin.interview = null;
  lastAssessmentType = null;
  codingResults = [];
  sqlResults = [];
  resumeFile = null;
  videoFile = null;
  const rc = document.getElementById('resume-results-card'); if(rc) rc.classList.add('hidden');
  const rf = document.getElementById('resume-filechip'); if(rf) rf.innerHTML = '';
  const raw = document.getElementById('resume-analyze-wrap'); if(raw) raw.style.display = 'none';
  const ic = document.getElementById('interview-results-card'); if(ic) ic.classList.add('hidden');
  const vf = document.getElementById('video-filechip'); if(vf) vf.innerHTML = '';
  const vaw = document.getElementById('video-analyze-wrap'); if(vaw) vaw.style.display = 'none';
  const at = document.getElementById('answer-text'); if(at) at.value = '';
  const cs = document.getElementById('coding-status'); if(cs){ cs.className='tag-pill pill-off'; cs.textContent='Not attempted'; }
  const cc = document.getElementById('btn-coding-continue'); if(cc) cc.disabled = true;
  refreshSidebarBadges();
}


function snapshotToHistory(reason){
  const cri = computeCRIObject();
  if(!cri || !twin.profile) return;
  history.unshift({
    ts: new Date(),
    domain: twin.profile.domain,
    role: twin.profile.role,
    assessmentType: getAssessmentType(),
    reason: reason || 'Checkpoint',
    total: cri.total, T: cri.T, R: cri.R, C: cri.C, I: cri.I, P: cri.P
  });
}
function renderHistory(){
  const wrap = document.getElementById('history-list');
  if(!wrap) return;
  if(history.length === 0){
    wrap.innerHTML = `<div class="empty-state">
      <h3>No history yet</h3>
      <p>Once you complete a full assessment cycle and save a checkpoint (or change your target domain), snapshots of your CRI will appear here so you can track improvement over time — like the "CRI: 74 → 81" progression described in your project doc.</p>
    </div>`;
    return;
  }
  const typeLabel = {coding:'Coding', sql:'SQL', quiz:'Quiz'};
  wrap.innerHTML = history.map(h=>`
    <div class="q-card">
      <div class="q-card-top">
        <span class="q-title">${h.domain} — ${h.role}</span>
        <span class="tag-pill pill-off">${h.ts.toLocaleDateString()} · ${h.ts.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}</span>
      </div>
      <div class="q-desc">${h.reason}</div>
      <div class="gauge-legend" style="margin-top:6px;">
        <div class="legend-row"><span class="legend-label" style="font-weight:600;color:var(--ink);">Career Readiness Index</span><span class="legend-val mono" style="font-size:18px;color:var(--cyan);">${h.total}</span></div>
        <div class="legend-row"><span class="legend-swatch" style="background:#45D8C0"></span><span class="legend-label">Technical</span><span class="legend-val mono">${h.T}</span></div>
        <div class="legend-row"><span class="legend-swatch" style="background:#F2A93B"></span><span class="legend-label">Resume</span><span class="legend-val mono">${h.R}</span></div>
        <div class="legend-row"><span class="legend-swatch" style="background:#7C9CF2"></span><span class="legend-label">${typeLabel[h.assessmentType] || 'Coding'}</span><span class="legend-val mono">${h.C}</span></div>
        <div class="legend-row"><span class="legend-swatch" style="background:#F2545B"></span><span class="legend-label">Communication</span><span class="legend-val mono">${h.I}</span></div>
        <div class="legend-row"><span class="legend-swatch" style="background:#C77DF2"></span><span class="legend-label">Projects/Certs</span><span class="legend-val mono">${h.P}</span></div>
      </div>
    </div>
  `).join('');
}

function prefillProfile(){
  const btn = document.getElementById('btn-save-profile');
  if(!twin.profile){ btn.textContent = 'Save profile & continue →'; populateRolesForDomain(''); return; }
  domainChangeGuard = true;
  document.getElementById('p-name').value = twin.profile.name;
  document.getElementById('p-degree').value = twin.profile.degree;
  document.getElementById('p-branch').value = twin.profile.branch;
  document.getElementById('p-cgpa').value = twin.profile.cgpa;
  document.getElementById('p-gradyear').value = twin.profile.gradYear;
  document.getElementById('p-domain').value = twin.profile.domain;
  populateRolesForDomain(twin.profile.domain);
  document.getElementById('p-role').value = twin.profile.role;
  updateRoleHint();
  domainChangeGuard = false;
  btn.textContent = 'Save changes';
}
async function saveProfile(e){
  e.preventDefault();
  const wasEditing = !!twin.profile;
  const btn = document.getElementById('btn-save-profile');
  
  const degree = document.getElementById('p-degree').value.trim();
  const branch = document.getElementById('p-branch').value.trim();
  const cgpaRaw = document.getElementById('p-cgpa').value;
  const gradYearRaw = document.getElementById('p-gradyear').value;
  const domain = document.getElementById('p-domain').value;
  const role = document.getElementById('p-role').value;
  
  if(!degree || !branch || !cgpaRaw || !gradYearRaw || !domain || !role) {
    alert("Please fill in all required fields.");
    return false;
  }
  
  const cgpa = parseFloat(cgpaRaw);
  if(isNaN(cgpa) || cgpa < 0 || cgpa > 10) {
    alert("Please enter a valid CGPA between 0 and 10.");
    return false;
  }
  
  const gradYear = parseInt(gradYearRaw, 10);
  if(isNaN(gradYear) || gradYear < 1970 || gradYear > 2100) {
    alert("Please enter a valid graduation year.");
    return false;
  }
  
  const payload = {
    degree: degree,
    branch: branch,
    cgpa: cgpa,
    graduation_year: gradYear,
    target_domain: domain,
    target_role: role
  };
  
  const token = localStorage.getItem("access_token");
  if(!token) return false;
  
  btn.disabled = true;
  const originalText = btn.textContent;
  btn.textContent = 'Saving...';
  
  try {
    const data = await apiFetch(API_BASE_URL + "/profile", {
      method: wasEditing ? "PUT" : "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: JSON.stringify(payload)
    });
    
    twin.profile = {
      name: document.getElementById('p-name').value.trim(),
      degree: data.degree,
      branch: data.branch,
      cgpa: data.cgpa,
      gradYear: data.graduation_year,
      domain: data.target_domain,
      role: data.target_role
    };
    document.getElementById('side-role').textContent = data.target_role;
    refreshSidebarBadges();
    goPage(wasEditing ? 'overview' : 'resume');
  } catch (err) {
    console.error(err);
    alert(err.message || "Network error. Could not save profile.");
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
  
  return false;
}

//  Resume upload + MOCK extraction
let resumeFile = null;
function handleResumeSelected(files){
  if(!files.length) return;
  resumeFile = files[0];
  
  if (resumeFile.type !== "application/pdf") {
    alert("Please select a PDF file.");
    resumeFile = null;
    return;
  }
  
  document.getElementById('resume-filechip').innerHTML =
    `<div class="file-chip"><span class="dot"></span>${resumeFile.name} · ${(resumeFile.size/1024).toFixed(0)} KB</div>`;
  document.getElementById('resume-analyze-wrap').style.display='flex';
  document.getElementById('resume-results-card').classList.add('hidden');
}

async function analyzeResume(){
  if(!resumeFile) return;
  const btn = document.getElementById('btn-analyze-resume');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Uploading & Parsing...';
  
  const token = localStorage.getItem("access_token");
  const formData = new FormData();
  formData.append("file", resumeFile);
  
  try {
    const data = await apiFetch(API_BASE_URL + "/resumes/upload", {
      method: "POST",
      headers: { "Authorization": "Bearer " + token },
      body: formData
    });
    
    populateResumeFromBackend(data);
    btn.textContent = 'Upload another resume';
  } catch(err) {
    console.error(err);
    alert(err.message || "Network error.");
    btn.textContent = 'Retry upload';
  } finally {
    btn.disabled = false;
  }
}

function populateResumeFromBackend(data) {
  const p = data.parsed_data;
  if (!p) return;
  
  twin.resume = {
    education: p.education || [],
    skills: p.skills || [],
    projects: p.projects || [],
    certifications: p.certifications || [],
    experience: p.experience || [],
    achievements: p.achievements || []
  };
  
  twin.resume.education.push(`Statistics: ${p.word_count || 0} words, ${p.character_count || 0} characters.`);
  const mlScoreStr = data.ml_resume_score !== null ? data.ml_resume_score : "ML score not available yet";
  twin.resume.education.push(`ML Resume Score: ${mlScoreStr}`);
  
  document.getElementById('resume-filechip').innerHTML =
    `<div class="file-chip"><span class="dot"></span>${data.file_name}</div>`;
  document.getElementById('resume-analyze-wrap').style.display='none';
  
  renderExtraction();
  refreshSidebarBadges();
}

function renderExtraction(){
  const r = twin.resume;
  document.getElementById('resume-results-card').classList.remove('hidden');
  
  const safeMap = (arr, fn, emptyMsg) => (arr && arr.length) ? arr.map(fn).join('') : `<li><span style="color:#888">${emptyMsg}</span></li>`;
  
  document.getElementById('ex-education').innerHTML = safeMap(r.education, e=>`<li>${e}</li>`, 'No education data extracted.');
  document.getElementById('ex-skills').innerHTML = (r.skills && r.skills.length) ? r.skills.map(s=>`<span class="chip">${s}</span>`).join('') : '<span style="color:#888">No skills extracted.</span>';
  
  document.getElementById('ex-projects').innerHTML = safeMap(r.projects, p => {
    const tech = (p.technologies && p.technologies.length) ? ` — [${p.technologies.join(', ')}]` : '';
    const desc = p.description ? `<br><small style="color:#aaa">${p.description}</small>` : '';
    return `<li><b>${p.name}</b>${tech}${desc}</li>`;
  }, 'No projects extracted.');
  
  document.getElementById('ex-certs').innerHTML = safeMap(r.certifications, c => {
    const meta = [c.issuer, c.date].filter(Boolean).join(' | ');
    return `<li><b>${c.name}</b>${meta ? ' — ' + meta : ''}</li>`;
  }, 'No certifications extracted.');
  
  document.getElementById('ex-exp').innerHTML = safeMap(r.experience, e => {
    const meta = [e.company, e.duration].filter(Boolean).join(' | ');
    const desc = e.description ? `<br><small style="color:#aaa">${e.description}</small>` : '';
    return `<li><b>${e.title}</b>${meta ? ' — ' + meta : ''}${desc}</li>`;
  }, 'No experience extracted.');
  
  document.getElementById('ex-achievements').innerHTML = safeMap(r.achievements, a=>`<li>${a}</li>`, 'No achievements extracted.');
}

// Technical assessment: 
function getAssessmentType(){
  const domain = twin.profile ? twin.profile.domain : null;
  return (DOMAINS[domain] && DOMAINS[domain].assessment) || 'coding';
}

const CODING_QUESTIONS = [
  {title:"Two Sum", diff:"Easy", desc:"Return indices of the two numbers that add up to a target value.", stubs:{
    python:"def two_sum(nums, target):\n    # your code here\n    pass",
    java:"class Solution {\n    public int[] twoSum(int[] nums, int target) {\n        // your code here\n    }\n}",
    cpp:"vector<int> twoSum(vector<int>& nums, int target) {\n    // your code here\n}",
    javascript:"function twoSum(nums, target) {\n  // your code here\n}",
    c:"int* twoSum(int* nums, int numsSize, int target, int* returnSize) {\n    // your code here\n}"
  }},
  {title:"Longest Substring Without Repeats", diff:"Medium", desc:"Find the length of the longest substring without repeating characters.", stubs:{
    python:"def longest_unique_substring(s):\n    # your code here\n    pass",
    java:"class Solution {\n    public int lengthOfLongestSubstring(String s) {\n        // your code here\n    }\n}",
    cpp:"int lengthOfLongestSubstring(string s) {\n    // your code here\n}",
    javascript:"function longestUniqueSubstring(s) {\n  // your code here\n}",
    c:"int lengthOfLongestSubstring(char* s) {\n    // your code here\n}"
  }},
  {title:"Merge Intervals", diff:"Hard", desc:"Merge all overlapping intervals in a list.", stubs:{
    python:"def merge_intervals(intervals):\n    # your code here\n    pass",
    java:"class Solution {\n    public int[][] merge(int[][] intervals) {\n        // your code here\n    }\n}",
    cpp:"vector<vector<int>> merge(vector<vector<int>>& intervals) {\n    // your code here\n}",
    javascript:"function mergeIntervals(intervals) {\n  // your code here\n}",
    c:"int** merge(int** intervals, int intervalsSize, int* intervalsColSize, int* returnSize, int** returnColumnSizes) {\n    // your code here\n}"
  }}
];

let SQL_QUESTIONS = [];

const QUIZ_QUESTIONS = {
  "Cloud Computing": [
    {q:"Which AWS service is primarily used for scalable object storage?", options:["EC2","S3","RDS","IAM"], correct:1},
    {q:"What does IAM manage in a cloud platform?", options:["Billing reports","Identity and access permissions","Network latency","Storage compression"], correct:1},
    {q:"Which of these is an Infrastructure-as-Code tool?", options:["Terraform","Figma","Excel","Photoshop"], correct:0}
  ],
  "DevOps / SRE": [
    {q:"What is the main purpose of a CI/CD pipeline?", options:["Design UI mockups","Automate build, test and deployment","Manage payroll","Encrypt databases"], correct:1},
    {q:"Which tool is most associated with container orchestration?", options:["Kubernetes","Tableau","Excel","Photoshop"], correct:0},
    {q:"SRE practices primarily focus on:", options:["Graphic design","System reliability and uptime","Sales forecasting","Content writing"], correct:1}
  ],
  "Cybersecurity": [
    {q:"What does SIEM stand for?", options:["Security Information and Event Management","System Internal Error Monitor","Secure Internet Email Method","Server Identity Encryption Module"], correct:0},
    {q:"Which of these is a common web application vulnerability?", options:["SQL Injection","Divide by Zero","Null Pointer","Merge Conflict"], correct:0},
    {q:"What is the primary purpose of a firewall?", options:["Speed up a CPU","Filter and control network traffic","Compress files","Render 3D graphics"], correct:1}
  ],
  "Networking / Infrastructure": [
    {q:"Which protocol resolves domain names into IP addresses?", options:["DNS","FTP","HTTP","SMTP"], correct:0},
    {q:"A router primarily operates at which OSI layer?", options:["Physical","Network","Session","Presentation"], correct:1},
    {q:"What does DHCP automate?", options:["Assigning IP addresses to devices","Encrypting emails","Compiling code","Rendering web pages"], correct:0}
  ],
  "Consulting / Product / Business Technology": [
    {q:"In product management, MVP refers to:", options:["Most Valuable Player","Minimum Viable Product","Maximum Value Proposal","Multi-Vendor Platform"], correct:1},
    {q:"Stakeholder management is best described as:", options:["Ignoring client feedback","Aligning expectations across involved parties","Writing backend code","Designing UI wireframes"], correct:1},
    {q:"A SWOT analysis evaluates:", options:["Strengths, Weaknesses, Opportunities, Threats","Sales, Wages, Operations, Taxes","Servers, Web, Ops, Tools","Speed, Weight, Output, Time"], correct:0}
  ]
};

let codingResults = [];
let sqlResults = [];
let quizAnswered = false;
let codingLang = 'python';
let lastAssessmentType = null;

function renderAssessmentPage(){
  const type = getAssessmentType();
  const title = document.getElementById('coding-title');
  const desc = document.getElementById('coding-desc');
  const langCard = document.getElementById('coding-lang-card');


  if(type !== lastAssessmentType){
    codingResults = [];
    sqlResults = [];
    quizAnswered = false;
    document.getElementById('coding-status').className = 'tag-pill pill-off';
    document.getElementById('coding-status').textContent = 'Not attempted';
    document.getElementById('btn-coding-continue').disabled = true;
    twin.coding = null;
    lastAssessmentType = type;
  }

  langCard.classList.toggle('hidden', type !== 'coding');
  const sideLbl = document.getElementById('side-coding-label');
  if(sideLbl) sideLbl.textContent = {coding:'Coding Test', sql:'SQL Test', quiz:'Technical Quiz'}[type] || 'Technical Test';
  if(type === 'sql'){
    title.textContent = 'SQL assessment';
    desc.textContent = "This domain is evaluated on SQL, not DSA-style coding. Three queries against sample schemas — in production these run against a real sandboxed database, not hidden test cases.";
    fetchSqlQuestions().then(() => renderSqlQuestions());
  } else if(type === 'quiz'){
    title.textContent = 'Technical assessment';
    desc.textContent = "This domain is evaluated through a technical MCQ round rather than a coding exercise — the same style commonly used to screen for this kind of role.";
    renderQuizQuestions();
  } else {
    title.textContent = 'Coding assessment';
    desc.textContent = 'Three problems, executed against hidden test cases. In production this runs on Judge0 via a Monaco-based editor; this preview simulates grading so you can see the scoring flow.';
    renderCodingQuestions();
  }
}

function changeCodingLang(lang){
  codingLang = lang;
  renderCodingQuestions();
}
function renderCodingQuestions(){
  const wrap = document.getElementById('coding-questions');
  wrap.innerHTML = CODING_QUESTIONS.map((q,i)=>`
    <div class="q-card">
      <div class="q-card-top">
        <span class="q-title">${i+1}. ${q.title}</span>
        <span class="q-diff diff-${q.diff.toLowerCase()}">${q.diff}</span>
      </div>
      <div class="q-desc">${q.desc}</div>
      <textarea class="code-editor" id="code-input-${i}" style="width:100%; font-family:'IBM Plex Mono', monospace; white-space:pre; border:1px solid var(--border); background:var(--panel2); color:#fff; padding:10px;">${(q.stubs[codingLang] || q.stubs.python).replace(/</g,'&lt;')}</textarea>
      <button class="btn btn-primary" onclick="runQuestion(${i})" id="run-btn-${i}">Run tests (Judge0)</button>
      <div class="q-result ${codingResults[i]===undefined ? 'hidden' : ''}" id="q-result-${i}">${codingResults[i]!==undefined ? codingResultHTML(codingResults[i]) : ''}</div>
    </div>
  `).join('');
}
async function fetchSqlQuestions() {
  if (SQL_QUESTIONS.length > 0) return;
  const token = localStorage.getItem("access_token");
  try {
    const data = await apiFetch(API_BASE_URL + "/assessments/sql/questions", {
      headers: { "Authorization": "Bearer " + token }
    });
    SQL_QUESTIONS = data.map(q => ({
      problem_id: q.problem_id,
      title: q.title,
      diff: "Medium",
      desc: q.description,
      schema: q.schema_info
    }));
  } catch (e) {
    console.error("Failed to fetch SQL questions");
  }
}

function renderSqlQuestions(){
  const wrap = document.getElementById('coding-questions');
  wrap.innerHTML = SQL_QUESTIONS.map((q,i)=>`
    <div class="q-card">
      <div class="q-card-top">
        <span class="q-title">${i+1}. ${q.title}</span>
        <span class="q-diff diff-${q.diff.toLowerCase()}">${q.diff}</span>
      </div>
      <div class="q-desc">${q.desc}</div>
      <div class="schema-block">-- schema\n${q.schema}</div>
      <textarea class="sql-input" id="sql-input-${i}" rows="4" placeholder="SELECT ..."></textarea>
      <button class="btn btn-primary" onclick="runSqlQuestion(${i})" id="sql-run-btn-${i}">Run query</button>
      <div class="q-result ${sqlResults[i]===undefined ? 'hidden' : ''}" id="sql-result-${i}">${sqlResults[i]!==undefined ? codingResultHTML(sqlResults[i]) : ''}</div>
    </div>
  `).join('');
}
function renderQuizQuestions(){
  const domain = twin.profile ? twin.profile.domain : null;
  const qs = QUIZ_QUESTIONS[domain] || [];
  const wrap = document.getElementById('coding-questions');
  wrap.innerHTML = qs.map((q,i)=>`
    <div class="q-card">
      <div class="q-card-top"><span class="q-title">${i+1}. ${q.q}</span></div>
      <div class="quiz-options">
        ${q.options.map((opt,oi)=>`
          <label class="quiz-option">
            <input type="radio" name="quiz-q-${i}" value="${oi}">
            <span>${opt}</span>
          </label>
        `).join('')}
      </div>
    </div>
  `).join('') + `<div class="form-actions" style="justify-content:flex-start;padding:0;">
      <button class="btn btn-primary" onclick="submitQuiz()" id="btn-submit-quiz">${quizAnswered ? 'Re-submit quiz' : 'Submit quiz'}</button>
    </div>`;
}
function submitQuiz(){
  const domain = twin.profile ? twin.profile.domain : null;
  const qs = QUIZ_QUESTIONS[domain] || [];
  if(qs.length === 0) return;
  let correct = 0;
  qs.forEach((q,i)=>{
    const sel = document.querySelector('input[name="quiz-q-'+i+'"]:checked');
    if(sel && parseInt(sel.value,10) === q.correct) correct++;
  });
  const pct = Math.round((correct/qs.length)*100);
  quizAnswered = true;
  twin.coding = {score:pct, type:'quiz', questions:qs.map((q,i)=>({title:q.q, score:null}))};
  document.getElementById('coding-status').className = 'tag-pill pill-ok';
  document.getElementById('coding-status').textContent = 'Quiz score: ' + correct + '/' + qs.length + ' (' + pct + '%)';
  document.getElementById('btn-coding-continue').disabled = false;
  document.getElementById('btn-submit-quiz').textContent = 'Re-submit quiz';
  refreshSidebarBadges();
}
function codingResultHTML(res){
  // res is the normalized response from backend
  if (typeof res === 'number') {
    // Fallback for sqlResults which still uses pct
    return `<span>${Math.round(res/10)}/10 test cases</span>
      <div class="bar-track"><div class="bar-fill" style="width:${res}%"></div></div>
      <span>${res}%</span>`;
  }
  
  const statusColor = res.passed ? 'var(--cyan)' : '#f44336';
  const out = res.stdout ? `<div><strong>Output:</strong><pre style="background:#000;padding:5px;max-height:100px;overflow:auto;color:#ccc">${res.stdout}</pre></div>` : '';
  const err = res.stderr ? `<div><strong style="color:#f44336;">Error:</strong><pre style="background:#000;color:#f44336;padding:5px;max-height:100px;overflow:auto;">${res.stderr}</pre></div>` : '';
  const cmp = res.compile_output ? `<div><strong style="color:#f44336;">Compile Error:</strong><pre style="background:#000;color:#f44336;padding:5px;max-height:100px;overflow:auto;">${res.compile_output}</pre></div>` : '';
  
  return `<div style="display:flex;flex-direction:column;gap:5px;">
    <strong style="color:${statusColor}">${res.status}</strong>
    <span style="color:${statusColor}">Passed: ${res.tests_passed} / ${res.tests_total} | Score: ${res.score}%</span>
    ${res.time ? `<small>Time: ${res.time}s | Memory: ${res.memory}KB</small>` : ''}
    ${out}
    ${err}
    ${cmp}
  </div>`;
}

async function runQuestion(i){
  const btn = document.getElementById('run-btn-'+i);
  const code = document.getElementById('code-input-'+i).value;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Submitting...';
  
  const token = localStorage.getItem("access_token");
  try {
    const data = await apiFetch(API_BASE_URL + "/assessments/code/run", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
      body: JSON.stringify({ problem_id: String(i), language: codingLang, source_code: code })
    });
    pollSubmission(data.submission_token, i, btn);
  } catch(err) {
    alert(err.message || "Network error."); btn.disabled = false; btn.textContent = 'Run tests (Judge0)';
  }
}

async function pollSubmission(submissionToken, i, btn) {
  const token = localStorage.getItem("access_token");
  let attempts = 0;
  
  const poll = async () => {
    attempts++;
    if (attempts > 30) {
      alert("Execution timed out.");
      btn.disabled = false;
      btn.textContent = 'Run tests (Judge0)';
      return;
    }
    
    try {
      const data = await apiFetch(API_BASE_URL + "/assessments/code/result/" + submissionToken, {
        headers: { "Authorization": "Bearer " + token }
      });
      
      // 1=In Queue, 2=Processing
      if (data.status_id <= 2) {
        btn.innerHTML = `<span class="spinner"></span>${data.status}...`;
        setTimeout(poll, 1000);
      } else {
        // Terminal state
        codingResults[i] = data; // Store full object
        const resultDiv = document.getElementById('q-result-'+i);
        resultDiv.classList.remove('hidden');
        resultDiv.innerHTML = codingResultHTML(data);
        
        btn.disabled = false;
        btn.textContent = 'Re-run tests';
        checkAssessmentComplete();
      }
    } catch(err) {
      alert(err.message || "Error checking result status.");
      btn.disabled = false;
      btn.textContent = 'Run tests (Judge0)';
    }
  };
  
  setTimeout(poll, 1000);
}
async function runSqlQuestion(i){
  const btn = document.getElementById('sql-run-btn-'+i);
  const code = document.getElementById('sql-input-'+i).value;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Executing...';
  
  const token = localStorage.getItem("access_token");
  try {
    const data = await apiFetch(API_BASE_URL + "/assessments/sql/run", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
      body: JSON.stringify({ problem_id: SQL_QUESTIONS[i].problem_id, source_code: code })
    });
    sqlResults[i] = data; // store the normalized response object
    
    const resultDiv = document.getElementById('sql-result-'+i);
    resultDiv.classList.remove('hidden');
    
    let html = `<div style="display:flex;flex-direction:column;gap:5px;">
      <strong style="color:${data.passed ? 'var(--cyan)' : '#f44336'}">${data.status}</strong>
      <span>Score: ${data.score}%</span>`;
      
    if (data.expected_columns && data.expected_columns.length > 0 && data.returned_rows) {
      html += `<table style="width:100%; border-collapse:collapse; margin-top:10px; font-size:12px;">
        <tr style="border-bottom:1px solid var(--border);">
          ${data.expected_columns.map(c => `<th style="padding:4px;text-align:left;">${c}</th>`).join('')}
        </tr>`;
      data.returned_rows.forEach(r => {
        html += `<tr style="border-bottom:1px solid #333;">
          ${r.map(v => `<td style="padding:4px;">${v !== null ? v : 'NULL'}</td>`).join('')}
        </tr>`;
      });
      html += `</table>`;
    } else if (data.status === 'Accepted' && data.returned_rows && data.returned_rows.length === 0) {
      html += `<div>No rows returned.</div>`;
    }
    
    html += `</div>`;
    resultDiv.innerHTML = html;
    
    btn.disabled = false;
    btn.textContent = 'Re-run query';
    checkAssessmentComplete();
  } catch(err) {
    alert(err.message || "Network error.");
    btn.disabled = false;
    btn.textContent = 'Run query';
  }
}
function checkAssessmentComplete(){
  const type = getAssessmentType();
  const results = type === 'sql' ? sqlResults : codingResults;
  const questions = type === 'sql' ? SQL_QUESTIONS : CODING_QUESTIONS;
  if(results.filter(r=>r!==undefined).length === questions.length){
    let avg = 0;
    if (type === 'coding' || type === 'sql') {
      // Use the actual score parsed by the backend
      const scoreSum = results.reduce((a, b) => a + (b.score || 0), 0);
      avg = Math.round(scoreSum / results.length);
    } else {
      avg = Math.round(results.reduce((a,b)=>a+b,0)/results.length);
    }
    twin.coding = {score:avg, type, questions:questions.map((q,i)=>({title:q.title, score: (type==='coding' || type==='sql') ? results[i].score : results[i]}))};
    document.getElementById('coding-status').className='tag-pill pill-ok';
    document.getElementById('coding-status').textContent = (type==='sql' ? 'SQL score: ' : 'Coding score: ') + avg + '%';
    document.getElementById('btn-coding-continue').disabled = false;
    refreshSidebarBadges();
  }
}

// Interview assessment 
let videoFile = null;
function handleVideoSelected(files){
  if(!files.length) return;
  videoFile = files[0];
  document.getElementById('video-filechip').innerHTML =
    `<div class="file-chip"><span class="dot"></span>${videoFile.name} · ${(videoFile.size/1024/1024).toFixed(1)} MB</div>`;
  document.getElementById('video-analyze-wrap').style.display='flex';
  document.getElementById('interview-results-card').classList.add('hidden');
}

function switchInterviewTab(tab){
  document.querySelectorAll('#page-interview .cri-tab').forEach(t=>t.classList.toggle('active', t.dataset.itab===tab));
  document.querySelectorAll('#page-interview .subpage').forEach(p=>p.classList.remove('active'));
  document.getElementById('itab-'+tab).classList.add('active');
}

let mediaRecorder, mediaStream, recordedChunks = [];
async function startRecording(){
  try{
    mediaStream = await navigator.mediaDevices.getUserMedia({video:true, audio:true});
    const preview = document.getElementById('record-preview');
    preview.srcObject = mediaStream;
    preview.style.display = 'block';
    recordedChunks = [];
    mediaRecorder = new MediaRecorder(mediaStream);
    mediaRecorder.ondataavailable = e => { if(e.data.size>0) recordedChunks.push(e.data); };
    mediaRecorder.onstop = () => {
      mediaStream.getTracks().forEach(t=>t.stop());
      document.getElementById('record-analyze-wrap').classList.remove('hidden');
    };
    mediaRecorder.start();
    document.getElementById('btn-start-record').classList.add('hidden');
    document.getElementById('btn-stop-record').classList.remove('hidden');
  }catch(err){
    alert("Couldn't access your camera or mic. Try the upload tab, or use \"Type instead\" if you don't have one.");
  }
}
function stopRecording(){
  if(mediaRecorder && mediaRecorder.state !== 'inactive') mediaRecorder.stop();
  document.getElementById('btn-stop-record').classList.add('hidden');
  const startBtn = document.getElementById('btn-start-record');
  startBtn.classList.remove('hidden');
  startBtn.textContent = 'Record again';
}


function analyzeInterview(mode){
  mode = mode || 'video';
  const btnId = mode==='text' ? 'btn-analyze-text' : (mode==='media' ? 'btn-analyze-record' : 'btn-analyze-video');
  const btn = document.getElementById(btnId);
  btn.disabled = true;

  if(mode === 'text'){
    btn.innerHTML = '<span class="spinner"></span>Scoring your answer…';
    const text = document.getElementById('answer-text').value.trim();
    setTimeout(()=>{
      const metrics = scoreTextAnswer(text);
      const avg = Math.round(Object.values(metrics).reduce((a,b)=>a+b,0)/Object.keys(metrics).length);
      twin.interview = {scores: metrics, avg, source: 'typed answer'};
      renderInterviewResults();
      btn.disabled = false;
      btn.textContent = 'Re-analyze answer';
      refreshSidebarBadges();
    }, 800);
    return;
  }

  btn.innerHTML = '<span class="spinner"></span>Transcribing &amp; scoring…';
  setTimeout(()=>{
    const metrics = {
      Clarity: 70 + Math.floor(Math.random()*20),
      Structure: 65 + Math.floor(Math.random()*25),
      Confidence: 68 + Math.floor(Math.random()*22),
      "Filler usage": 72 + Math.floor(Math.random()*20),
      Relevance: 74 + Math.floor(Math.random()*18)
    };
    const avg = Math.round(Object.values(metrics).reduce((a,b)=>a+b,0)/Object.keys(metrics).length);
    twin.interview = {scores: metrics, avg, source: mode==='media' ? 'recorded video' : 'uploaded video'};
    renderInterviewResults();
    btn.disabled = false;
    btn.textContent = 'Re-analyze response';
    refreshSidebarBadges();
  }, 1600);
}

function scoreTextAnswer(text){
  text = text || '';
  const words = text.split(/\s+/).filter(Boolean);
  const wordCount = words.length;
  const sentences = text.split(/[.!?]+/).filter(s=>s.trim().length>0);
  const sentenceCount = sentences.length || 1;
  const avgSentenceLen = wordCount / sentenceCount;
  const lower = text.toLowerCase();

  const countMatches = (phrase) => {
    const re = new RegExp('\\b' + phrase.replace(/ /g,'\\s+') + '\\b', 'g');
    const m = lower.match(re);
    return m ? m.length : 0;
  };
  const fillerWords = ['um','uh','like','you know','basically','actually','sort of','kind of','i mean','literally'];
  const fillerCount = fillerWords.reduce((sum,f)=>sum + countMatches(f), 0);
  const hedgeWords = ['maybe','i think','not sure','probably','i guess','possibly'];
  const hedgeCount = hedgeWords.reduce((sum,h)=>sum + countMatches(h), 0);

  const fillerRate = wordCount ? fillerCount / wordCount : 0;
  const fillerScore = Math.max(30, Math.round(100 - fillerRate*600));
  const structureScore = (sentenceCount>=4 && sentenceCount<=10) ? 88 : (sentenceCount>=2 ? 70 : 42);
  const clarityScore = (avgSentenceLen>=8 && avgSentenceLen<=22) ? 85 : (avgSentenceLen>0 ? 60 : 25);
  const confidenceScore = Math.max(35, Math.round(100 - hedgeCount*10));
  const relevanceScore = wordCount>40 ? 78 : (wordCount>0 ? 55 : 20);

  return {
    Clarity: clarityScore,
    Structure: structureScore,
    Confidence: confidenceScore,
    "Filler usage": fillerScore,
    Relevance: relevanceScore
  };
}

function renderInterviewResults(){
  document.getElementById('interview-results-card').classList.remove('hidden');
  const wrap = document.getElementById('interview-metrics');
  wrap.innerHTML = Object.entries(twin.interview.scores).map(([k,v])=>`
    <div class="metric-row">
      <div class="metric-name">${k}</div>
      <div class="metric-bar-track"><div class="metric-bar-fill" style="width:${v}%"></div></div>
      <div class="metric-val mono">${v}</div>
    </div>
  `).join('');
  const source = twin.interview.source || 'uploaded video';
  const note = source === 'typed answer'
    ? 'Filler-word rate, sentence structure and hedging language are computed directly from your text. Relevance is a lightweight word-count estimate — full semantic relevance scoring needs an LLM call, as in the full pipeline.'
    : 'In this preview, video scoring is simulated. In production this comes from a Whisper transcript run through the same feature scoring, plus an LLM judgment of structure and relevance.';
  document.getElementById('interview-explain').innerHTML =
    `<b>Communication score: ${twin.interview.avg}/100</b> — based on your ${source}. ${note}`;
}

//  Sidebar 
function refreshSidebarBadges(){
  setBadge('profile', !!twin.profile);
  setBadge('resume', !!twin.resume);
  setBadge('coding', !!twin.coding);
  setBadge('interview', !!twin.interview);
  setBadge('cri', !!(twin.profile && twin.resume && twin.coding && twin.interview));
}
function setBadge(page, done){
  const link = document.querySelector('.side-link[data-page="'+page+'"]');
  const badge = document.getElementById('badge-'+page);
  if(done){ link.classList.add('done'); badge.innerHTML='✓'; } else { link.classList.remove('done'); }
}

function renderOverview(){
  const flow = [
    {key:'profile', title:'Student profile', desc:'Basic info + target role', page:'profile'},
    {key:'resume', title:'Resume intelligence', desc:'Upload &amp; extract resume.pdf', page:'resume'},
    {key:'coding', title:'Technical assessment', desc:'Coding, SQL or quiz — based on your domain', page:'coding'},
    {key:'interview', title:'Interview assessment', desc:'Communication scoring', page:'interview'},
    {key:'cri', title:'CRI &amp; recommendations', desc:'Explainable score + roadmap', page:'cri'}
  ];
  document.getElementById('flow-list').innerHTML = flow.map(f=>{
    const complete = !!twin[f.key] || (f.key==='cri' && twin.profile && twin.resume && twin.coding && twin.interview);
    return `<li class="flow-item ${complete?'complete':''}">
      <div class="flow-check"></div>
      <div class="flow-body"><h4>${f.title}</h4><p>${f.desc}</p></div>
      <span class="flow-arrow">${complete?'Done':'Open →'}</span>
    </li>`;
  }).join('');
  document.querySelectorAll('#flow-list .flow-item').forEach((el,i)=>{
    el.style.cursor='pointer';
    el.onclick = ()=>goPage(flow[i].page);
  });

  if(twin.profile){
    document.getElementById('ov-role').textContent = twin.profile.role || 'Not set';
    document.getElementById('ov-domain').textContent = twin.profile.domain || '';
  }
  const cri = computeCRIObject();
  document.getElementById('ov-cri').textContent = cri ? cri.total : '—';
  document.getElementById('ov-gaps').textContent = cri ? cri.gaps.filter(g=>!g.has).length : '—';
}

function computeCRIObject(){
  if(!(twin.profile && twin.resume && twin.coding && twin.interview)) return null;
  const domainData = DOMAINS[twin.profile.domain];
  if(!domainData) return null;

  const studentSkills = twin.resume.skills.map(s=>s.toLowerCase());
  const gaps = domainData.skills.map(([skill, importance])=>({
    skill, importance,
    has: studentSkills.some(s=> s.includes(skill.toLowerCase().split('/')[0]) || skill.toLowerCase().includes(s))
  }));
  const matched = gaps.filter(g=>g.has).length;
  const T = Math.round((matched/gaps.length)*100);

  const R = Math.min(100, Math.round(
    (twin.resume.skills.length*4) + (twin.resume.projects.length*10) + (twin.resume.certifications.length*8) + (twin.resume.experience.length*10) + 20
  ));
  const C = twin.coding.score;
  const I = twin.interview.avg;
  const P = Math.min(100, twin.resume.projects.length*20 + twin.resume.certifications.length*15 + 10);

  const total = Math.round(T*0.30 + R*0.15 + C*0.20 + I*0.15 + P*0.20);

  return {total, T, R, C, I, P, gaps};
}

function renderCRI(){
  const cri = computeCRIObject();
  if(!cri){
    document.getElementById('cri-empty').classList.remove('hidden');
    document.getElementById('cri-content').classList.add('hidden');
    return;
  }
  document.getElementById('cri-empty').classList.add('hidden');
  document.getElementById('cri-content').classList.remove('hidden');

  // Gauge
  drawGauge(cri);

  // Explainability
  const strengths = cri.gaps.filter(g=>g.has).map(g=>g.skill);
  const weaknesses = cri.gaps.filter(g=>!g.has).map(g=>g.skill);
  document.getElementById('sg-strengths').innerHTML = strengths.length ? strengths.map(s=>`<li>✓ ${s}</li>`).join('') : '<li>No matched required skills yet</li>';
  document.getElementById('sg-weaknesses').innerHTML = weaknesses.length ? weaknesses.map(s=>`<li>✗ ${s}</li>`).join('') : '<li>No gaps — great work</li>';

  // Gaps tab
  document.getElementById('gaps-role-line').textContent = `Comparing your Digital Twin against the ${twin.profile.domain} skill benchmark (target role: ${twin.profile.role}) — ${cri.gaps.length} tracked skills.`;
  document.getElementById('gaps-list').innerHTML = cri.gaps.slice().sort((a,b)=>b.importance-a.importance).map(g=>{
    const priority = g.has ? null : (g.importance>=5 ? 'critical' : g.importance>=3 ? 'moderate' : 'weak');
    return `<div class="gap-row">
      <span class="gap-skill">${g.has?'✓':'✗'} ${g.skill}</span>
      ${g.has ? '<span class="tag-pill pill-ok">Matched</span>' : `<span class="gap-priority pr-${priority}">${priority}</span>`}
    </div>`;
  }).join('');

  // Recommendations tab
  const missing = cri.gaps.filter(g=>!g.has).sort((a,b)=>b.importance-a.importance);
  document.getElementById('recs-list').innerHTML = missing.length ? missing.map(g=>{
    const priority = g.importance>=5 ? 'High' : g.importance>=3 ? 'Medium' : 'Low';
    return `<div class="rec-card">
      <div class="rec-card-top"><h4>${g.skill}</h4><span class="tag-pill ${priority==='High'?'pill-warn':'pill-off'}">${priority} priority</span></div>
      <div class="rec-reason">Your target domain (${twin.profile.domain}, target role: ${twin.profile.role}) lists <b>${g.skill}</b> as a required skill. Your Digital Twin currently shows no matching evidence of it in your resume or projects.</div>
      <div class="rec-meta">
        <div class="rec-meta-item">Estimated time<b>${priority==='High'?'3–4 weeks':'1–2 weeks'}</b></div>
        <div class="rec-meta-item">Suggested project<b>${suggestProject(g.skill)}</b></div>
        <div class="rec-meta-item">Expected CRI lift<b>+${priority==='High'?'4–6':'1–3'} pts</b></div>
      </div>
    </div>`;
  }).join('') : '<p style="color:var(--muted);font-size:13px;">No critical gaps found — nice work. Consider deepening your strongest skills instead.</p>';

  // Roadmap tab
  const weeks = [];
  let wk = 1;
  missing.forEach(g=>{
    weeks.push({wk: `Week ${wk}–${wk+1}`, title: g.skill});
    wk += 2;
    if(wk>11) wk = 1;
  });
  if(weeks.length===0) weeks.push({wk:'Week 1–2', title:'Advanced practice in your strongest area'});
  while(weeks.length < 6){ weeks.push({wk:`Week ${weeks.length*2+1}–${weeks.length*2+2}`, title:'Portfolio project / mock interview practice'}); }
  document.getElementById('roadmap-track').innerHTML = weeks.slice(0,6).map(w=>`
    <div class="week-block"><div class="wk">${w.wk}</div><div class="wtitle">${w.title}</div></div>
  `).join('');
}

function suggestProject(skill){
  const map = {
    "Docker":"Containerize an existing ML/web project",
    "Cloud":"Deploy a model or app on a free-tier cloud instance",
    "Deep Learning":"Build a CNN image classifier",
    "TensorFlow/PyTorch":"Reimplement a classic model from scratch",
    "DSA":"Solve 2 problems/day for 3 weeks on a practice platform",
    "Power BI":"Build a dashboard from a public dataset",
    "Statistics":"Redo an A/B test analysis on sample data",
    "React":"Rebuild this dashboard's UI in React",
    "Node.js":"Build a REST API for a small app",
    "Git":"Contribute to a small open-source repo"
  };
  return map[skill] || ('Small applied project using ' + skill);
}

function drawGauge(cri){
  const typeLabel = {coding:'Coding', sql:'SQL', quiz:'Quiz'}[getAssessmentType()] || 'Coding';
  const parts = [
    {label:'Technical', val:cri.T, weight:30, color:'#45D8C0'},
    {label:'Resume', val:cri.R, weight:15, color:'#F2A93B'},
    {label:typeLabel, val:cri.C, weight:20, color:'#7C9CF2'},
    {label:'Communication', val:cri.I, weight:15, color:'#F2545B'},
    {label:'Projects/Certs', val:cri.P, weight:20, color:'#C77DF2'}
  ];
  const cx=100, cy=100, baseR=88;
  let svg = `<circle cx="${cx}" cy="${cy}" r="${baseR}" fill="none" stroke="#1B2130" stroke-width="10"/>`;
  parts.forEach((p,i)=>{
    const r = baseR - i*15;
    const circumference = 2*Math.PI*r;
    const dash = (p.val/100)*circumference;
    svg += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${p.color}" stroke-width="8" stroke-linecap="round"
      stroke-dasharray="${dash} ${circumference}" transform="rotate(-90 ${cx} ${cy})" opacity="0.95"/>`;
  });
  svg += `<text x="100" y="94" text-anchor="middle" class="gauge-score mono">${cri.total}</text>
          <text x="100" y="116" text-anchor="middle" fill="#8A93A6" font-size="11" font-family="IBM Plex Mono">/ 100</text>`;
  document.getElementById('gauge-svg').innerHTML = svg;

  document.getElementById('gauge-legend').innerHTML = parts.map(p=>`
    <div class="legend-row">
      <span class="legend-swatch" style="background:${p.color}"></span>
      <span class="legend-label">${p.label}</span>
      <span class="legend-val mono">${p.val}</span>
      <span class="legend-weight">×${p.weight}%</span>
    </div>
  `).join('');
}

// CRI sub-tabs 
function switchCriTab(sub){
  document.querySelectorAll('#page-cri .cri-tab').forEach(t=>t.classList.toggle('active', t.dataset.sub===sub));
  document.querySelectorAll('#page-cri .subpage').forEach(s=>s.classList.remove('active'));
  document.getElementById('sub-'+sub).classList.add('active');
}

