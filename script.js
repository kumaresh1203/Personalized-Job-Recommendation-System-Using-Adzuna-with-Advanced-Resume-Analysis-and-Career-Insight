const PLATFORM_ORDER = {
    youtube: 1, coursera: 2, udemy: 3, khan: 4,
    freecodecamp: 5, docs: 6, github: 7, google: 8, other: 9
};

function classifyResource(r) {
    const t = ((r.title || '') + ' ' + (r.url || '')).toLowerCase();
    if (t.includes('youtube') || t.includes('youtu.be'))  return 'youtube';
    if (t.includes('freecodecamp')) return 'freecodecamp';
    if (t.includes('coursera'))     return 'coursera';
    if (t.includes('udemy'))        return 'udemy';
    if (t.includes('khanacademy') || /khan/i.test(t)) return 'khan';
    if (t.includes('docs.') || t.includes('documentation') ||
        t.includes('developer.mozilla') || t.includes('w3schools') ||
        t.includes('learn.microsoft') || t.includes('pytorch.org') ||
        t.includes('tensorflow.org') || t.includes('react.dev') ||
        t.includes('nodejs.org') || t.includes('scikit-learn.org') ||
        t.includes('docs.spring.io') || t.includes('typescriptlang.org') ||
        t.includes('git-scm.com') || t.includes('python.langchain.com') ||
        t.includes('learning.postman.com') || t.includes('learnprompting.org'))
        return 'docs';
    if (t.includes('deeplearning.ai')) return 'google';
    if (t.includes('huggingface'))  return 'docs';
    if (t.includes('github'))  return 'github';
    if (t.includes('google'))  return 'google';
    return 'other';
}

function shortTitle(r) {
    const raw = r.title || r.url || 'Resource';
    const title = raw
        .replace(/^https?:\/\/(www\.)?/, '')
        .replace(/\s*[-–]\s*(coursera|udemy|youtube|freecodecamp|w3schools|mdn web docs|official docs?)\s*/gi, '')
        .replace(/\s*\(youtube\)/gi, '')
        .replace(/full course/gi, 'Course')
        .trim();
    return title.length > 42 ? title.slice(0, 40) + '…' : title;
}

// Pill dropdown
let _pillCounter = 0;
function renderMissingSkillPills(items) {
    if (!items || !items.length) return '';

    const showNumbers = items.length > 1;

    const pills = items.map((item, idx) => {
        const uid      = `sdrop-${++_pillCounter}`;
        const seqBadge = showNumbers ? `<span class="pill-seq">${idx + 1}</span>` : '';

        return `
        <div class="skill-pill-wrapper"
             onmouseenter="openSkillDropdown(this)"
             onmouseleave="closeSkillDropdown(this)">
            <button class="skill-pill-btn skill-pill-neutral"
                    data-uid="${uid}"
                    type="button">
                ${seqBadge}
                ${cap(item.skill)}
            </button>
            ${buildDropdown(item.skill, item.resources || [], uid)}
        </div>`;
    }).join('');

    return `
        <div class="skill-pills-row">${pills}</div>`;
}

function buildDropdown(skill, resources, uid) {
    if (!resources.length) {
        return `
        <div class="skill-dropdown" id="${uid}">
            <div class="sdrop-header">Learn <strong>${cap(skill)}</strong> at:</div>
            <div class="sdrop-empty">No resources found — try searching online.</div>
        </div>`;
    }

    const sorted = [...resources].sort((a, b) =>
        (PLATFORM_ORDER[classifyResource(a)] ?? 99) -
        (PLATFORM_ORDER[classifyResource(b)] ?? 99)
    );

    const links = sorted.map(r => `
        <a href="${r.url || '#'}" target="_blank" rel="noopener noreferrer" class="sdrop-link">
            <span class="sdrop-link-text">${shortTitle(r)}</span>
        </a>`
    ).join('');

    return `
    <div class="skill-dropdown" id="${uid}">
        <div class="sdrop-header">Learn <strong>${cap(skill)}</strong> at:</div>
        <div class="sdrop-links">${links}</div>
    </div>`;
}

function openSkillDropdown(wrapper) {
    const btn  = wrapper.querySelector('.skill-pill-btn');
    const uid  = btn && btn.dataset.uid;
    const drop = uid && document.getElementById(uid);
    if (!drop) return;
    drop.classList.add('open');
    btn.classList.add('active');
}

function closeSkillDropdown(wrapper) {
    const btn  = wrapper.querySelector('.skill-pill-btn');
    const uid  = btn && btn.dataset.uid;
    const drop = uid && document.getElementById(uid);
    if (!drop) return;
    drop.classList.remove('open');
    btn.classList.remove('active');
}

// DOM refs
const uploadBox    = document.getElementById('uploadBox');
const fileInput    = document.getElementById('fileInput');
const analyzeBtn   = document.getElementById('analyzeBtn');
const loading      = document.getElementById('loading');
const results      = document.getElementById('results');
const fileInfo     = document.getElementById('fileInfo');
const fileInfoName = document.getElementById('fileInfoName');

let selectedFile = null;

// Upload interactions
uploadBox.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', e => {
    if (e.target.files.length > 0) setFile(e.target.files[0]);
});

uploadBox.addEventListener('dragover', e => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});
uploadBox.addEventListener('dragleave', () => uploadBox.classList.remove('dragover'));
uploadBox.addEventListener('drop', e => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
});

function setFile(file) {
    selectedFile = file;
    uploadBox.classList.add('file-selected');
    uploadBox.querySelector('h3').textContent = 'Resume ready to analyze!';
    uploadBox.querySelector('p').textContent  = file.name;
    if (fileInfo) {
        fileInfoName.textContent = file.name;
        fileInfo.classList.add('visible');
    }
    analyzeBtn.disabled = false;
}

// Analyze
analyzeBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('resume', selectedFile);
    loading.style.display = 'block';
    results.style.display = 'none';
    analyzeBtn.disabled   = true;

    try {
        const response = await fetch('/analyze', { method: 'POST', body: formData });
        const data     = await response.json();

        if (data.error) {
            results.innerHTML = `<div class="error">${data.error}</div>`;
        } else {
            displayResults(data);
        }
        results.style.display = 'block';
    } catch (err) {
        results.innerHTML = `<div class="error">Error: ${err.message}</div>`;
        results.style.display = 'block';
    } finally {
        loading.style.display = 'none';
        analyzeBtn.disabled   = false;
    }
});

// Tab switcher
function initTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.tab;
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(`tab-${target}`).classList.add('active');
        });
    });
}

// Main render
function displayResults(data) {
    _pillCounter = 0;

    const jobs    = data.recommended_jobs || [];
    const careers = data.career_insights  || {};
    const skills  = data.skills           || [];
    const techSk  = data.technical_skills || [];
    const softSk  = data.soft_skills      || [];

    results.innerHTML = `
        ${renderTabs(jobs.length, Object.keys(careers).length)}
        <div class="tab-panel active" id="tab-overview">
            ${renderOverview(data, skills, techSk, softSk)}
        </div>
        <div class="tab-panel" id="tab-jobs">${renderJobs(jobs)}</div>
        <div class="tab-panel" id="tab-careers">${renderCareerInsights(careers)}</div>
    `;

    initTabs();
    initCareerCards();
    initSkillFilter();
    animateStats();
}

// Tabs bar
function renderTabs(jobCount, careerCount) {
    return `
    <div class="tabs-wrapper">
        <button class="tab-btn active" data-tab="overview">Overview</button>
        <button class="tab-btn" data-tab="jobs">
            Jobs <span class="tab-badge">${jobCount}</span>
        </button>
        <button class="tab-btn" data-tab="careers">
            Career Paths <span class="tab-badge">${careerCount}</span>
        </button>
    </div>`;
}

// Overview tab
function renderOverview(data, skills, techSk, softSk) {
    const techSet  = new Set(techSk.map(s => s.toLowerCase()));
    const softSet  = new Set(softSk.map(s => s.toLowerCase()));
    const expClass =
        data.experience_level === 'Fresher'    ? 'exp-fresher' :
        data.experience_level === 'Junior'     ? 'exp-junior'  :
        data.experience_level === 'Mid-Level'  ? 'exp-mid'     : 'exp-senior';

    return `
    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-value" data-target="${data.skills_count || 0}">0</div>
            <div class="stat-label">Skills Found</div>
        </div>
        <div class="stat-card">
            <div class="stat-value" data-target="${data.experience_years || 0}">0</div>
            <div class="stat-label">Years Exp.</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${data.education_level || '—'}</div>
            <div class="stat-label">Education</div>
        </div>
        <div class="stat-card">
            <div class="stat-value" style="font-size:1rem;padding-top:6px">
                ${data.experience_level || '—'}
            </div>
            <div class="stat-label">Level</div>
        </div>
    </div>

    <div class="card">
        <div class="card-title">Resume Summary</div>
        <div class="summary-grid">
            <div class="summary-item">
                <div class="summary-item-label">Experience</div>
                <div class="summary-item-value">
                    ${data.experience_years} yr${data.experience_years !== 1 ? 's' : ''}
                    <span class="exp-badge ${expClass}">${data.experience_level}</span>
                </div>
            </div>
            <div class="summary-item">
                <div class="summary-item-label">Education</div>
                <div class="summary-item-value">${data.education_level || 'Not Specified'}</div>
            </div>
            <div class="summary-item">
                <div class="summary-item-label">Email</div>
                <div class="summary-item-value"
                     style="font-size:0.82rem;word-break:break-all">
                     ${data.contact?.email || 'Not found'}
                </div>
            </div>
            <div class="summary-item">
                <div class="summary-item-label">Phone</div>
                <div class="summary-item-value">${data.contact?.phone || 'Not found'}</div>
            </div>
        </div>
        <div class="summary-text">${data.summary || ''}</div>
    </div>

    <div class="card">
        <div class="card-title">Skills Extracted</div>
        <div class="skills-filter">
            <button class="skill-filter-btn active" data-filter="all">
                All (${skills.length})
            </button>
            ${techSk.length
                ? `<button class="skill-filter-btn" data-filter="tech">
                       Technical (${techSk.length})
                   </button>` : ''}
            ${softSk.length
                ? `<button class="skill-filter-btn" data-filter="soft">
                       Soft Skills (${softSk.length})
                   </button>` : ''}
        </div>
        <div class="skills-cloud">
            ${skills.map(skill => {
                const key  = skill.toLowerCase();
                const type = techSet.has(key) ? 'tech' : softSet.has(key) ? 'soft' : 'tech';
                return `<span class="skill-tag ${type}" data-type="${type}">${skill}</span>`;
            }).join('')}
        </div>
    </div>`;
}

// Jobs tab
function renderJobs(jobs) {
    if (!jobs.length)
        return `<div class="card"><p style="color:var(--gray-400)">No job matches found.</p></div>`;

    const jobsHtml = jobs.map(job => {
        const pct      = job.match_score || 0;
        const badgeClr = pct >= 70 ? '#10b981' : pct >= 45 ? '#f59e0b' : '#9ca3af';

        const matchedHtml = (job.matching_skills || []).slice(0, 6).map(s =>
            `<span class="job-skill-matched">${cap(s)}</span>`
        ).join('');

        const applyBtn = job.apply_link
            ? `<a href="${job.apply_link}" target="_blank"
                  rel="noopener" class="apply-btn">Apply Now</a>`
            : '';

        return `
        <div class="job-card" data-score="${pct}">
            <div class="job-card-top" onclick="toggleJob(this)">
                <div class="job-main">
                    <div class="job-title">${job.title}</div>
                    <div class="job-company">${job.company}</div>
                    <div class="job-pills">
                        ${job.location
                            ? `<span class="job-pill">${job.location}</span>` : ''}
                        ${job.is_remote
                            ? `<span class="job-pill remote">Remote</span>` : ''}
                    </div>
                </div>
                <div class="career-right">
                    <div class="career-match-badge"
                         style="background:${badgeClr}">${pct}%</div>
                    <button class="job-expand-btn"
                            onclick="event.stopPropagation()">▾</button>
                </div>
            </div>
            <div class="job-card-body">
                <div class="job-card-body-inner">
                    ${matchedHtml
                        ? `<div class="skill-row-label">Matching Skills</div>
                           <div class="job-skill-row">${matchedHtml}</div>`
                        : ''}
                    ${applyBtn}
                </div>
            </div>
        </div>`;
    }).join('');

    return `
    <div class="card">
        <div class="card-title">Recommended Jobs</div>
        <div id="jobs-list">${jobsHtml}</div>
    </div>`;
}

function toggleJob(topEl) {
    const card = topEl.closest('.job-card');
    const body = card.querySelector('.job-card-body');
    const btn  = card.querySelector('.job-expand-btn');
    const open = body.classList.toggle('open');
    btn.classList.toggle('open', open);
}

// Career Insights tab
function renderCareerInsights(careerInsights) {
    if (!Object.keys(careerInsights).length) {
        return `<div class="card">
                    <p style="color:var(--gray-400)">No career insights available.</p>
                </div>`;
    }

    const sorted = Object.entries(careerInsights).sort((a, b) =>
        (b[1].match_percent || 0) - (a[1].match_percent || 0)
    );

    const cardsHtml = sorted.map(([role, data]) => {
        const pct        = (data.match_percent || 0).toFixed(1);
        const matched    = data.matched_skills || [];
        const missingC   = data.missing_core   || [];
        const badgeColor = pct >= 70 ? '#059669' : pct >= 50 ? '#d97706' : '#94a3b8';

        const matchedHtml = matched.length
            ? `<div class="career-skills-section">
                   <div class="career-section-label">Matching Skills</div>
                   <div class="career-skills-list">
                       ${matched.map(s =>
                           `<span class="skill-chip skill-chip--matched">${cap(s)}</span>`
                       ).join('')}
                   </div>
               </div>`
            : '';

        const missingHtml = missingC.length
            ? `<div class="career-skills-section">
                   <div class="career-section-label">Skills to Learn</div>
                   ${renderMissingSkillPills(missingC)}
               </div>`
            : '';

        return `
        <div class="career-card">
            <div class="career-card-header" onclick="toggleCareer(this)">
                <div class="career-info">
                    <div class="career-title">${role}</div>
                    <div class="career-meta">
                        <span class="meta-chip">${matched.length} matched</span>
                        <span class="meta-chip">${missingC.length} to learn</span>
                    </div>
                </div>
                <div class="career-right">
                    <div class="career-match-badge"
                         style="background:${badgeColor}">${pct}%</div>
                    <span class="career-chevron">▾</span>
                </div>
            </div>
            <div class="career-card-body">
                <div class="career-card-body-inner">
                    ${matchedHtml}
                    ${missingHtml}
                </div>
            </div>
        </div>`;
    }).join('');

    return `
    <div class="card">
        <div class="card-title">Career Path Recommendations</div>
        ${cardsHtml}
    </div>`;
}

function toggleCareer(headerEl) {
    headerEl.closest('.career-card').classList.toggle('open');
}

function initCareerCards() {
    document.querySelectorAll('.career-card').forEach((card, i) => {
        if (i < 2) card.classList.add('open');
    });
}

// Animated counters
function animateStats() {
    document.querySelectorAll('.stat-value[data-target]').forEach(el => {
        const target = parseInt(el.dataset.target, 10);
        if (!target) { el.textContent = '0'; return; }
        let current = 0;
        const step  = Math.ceil(target / 30);
        const timer = setInterval(() => {
            current = Math.min(current + step, target);
            el.textContent = current;
            if (current >= target) clearInterval(timer);
        }, 35);
    });
}

// Skill filter
function initSkillFilter() {
    document.querySelectorAll('.skill-filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.skill-filter-btn')
                    .forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const filter = btn.dataset.filter;
            document.querySelectorAll('.skill-tag').forEach(tag => {
                const type = tag.dataset.type || 'all';
                tag.classList.toggle('hidden',
                    filter !== 'all' &&
                    type !== filter &&
                    !(filter === 'tech' && type === '')
                );
            });
        });
    });
}

// Helpers
function cap(str) {
    return str ? str.charAt(0).toUpperCase() + str.slice(1) : '';
}