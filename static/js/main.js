/**
 * main.js – LandValue | Land Price Detection System
 * ==================================================
 * Handles all client-side interactivity:
 *  - Flash message auto-dismiss
 *  - Facility card toggle visual feedback
 *  - Land size unit converter (sq.yards ↔ acres)
 *  - Live price-per-sqyard estimate on predict form
 *  - Animated number counters on home page
 *  - Navbar active-link highlighting
 */

'use strict';

document.addEventListener('DOMContentLoaded', function () {
    initFlashDismiss();
    initFacilityCards();
    initUnitConverter();
    initLivePriceEstimate();
    initCounterAnimation();
    initNavHighlight();
});


/* ─────────────────────────────────────────────────────────
   FLASH MESSAGE AUTO-DISMISS  (after 4.5 seconds)
───────────────────────────────────────────────────────── */
function initFlashDismiss() {
    setTimeout(function () {
        document.querySelectorAll('.flash-container .alert').forEach(function (el) {
            if (typeof bootstrap !== 'undefined') {
                bootstrap.Alert.getOrCreateInstance(el).close();
            } else {
                el.style.opacity = '0';
                el.style.transition = 'opacity 0.5s';
                setTimeout(() => el.remove(), 500);
            }
        });
    }, 4500);
}


/* ─────────────────────────────────────────────────────────
   FACILITY CARDS – visual toggle on predict form
───────────────────────────────────────────────────────── */
function initFacilityCards() {
    document.querySelectorAll('.fac-check').forEach(function (cb) {
        // Restore state on page load (browser back-button)
        applyFacilityStyle(cb);

        cb.addEventListener('change', function () {
            applyFacilityStyle(this);
            updateLiveEstimate(); // Recalculate live estimate when facility toggled
        });
    });
}

function applyFacilityStyle(cb) {
    const card = cb.nextElementSibling;
    if (!card) return;
    if (cb.checked) {
        card.style.borderColor  = 'var(--gold)';
        card.style.background   = 'rgba(201,168,76,0.12)';
        card.style.boxShadow    = '0 0 0 2px rgba(201,168,76,0.2)';
        card.style.transform    = 'translateY(-2px)';
    } else {
        card.style.borderColor  = 'var(--border)';
        card.style.background   = 'var(--dark-3)';
        card.style.boxShadow    = 'none';
        card.style.transform    = 'none';
    }
}


/* ─────────────────────────────────────────────────────────
   UNIT CONVERTER  (sq.yards ↔ acres  ↔  sq.feet)
   Adds a small converter widget below the land-size input
   if it exists on the current page.
───────────────────────────────────────────────────────── */
function initUnitConverter() {
    const sizeInput = document.querySelector('input[name="land_size"]');
    if (!sizeInput) return;

    // Create converter row beneath the input
    const wrapper = document.createElement('div');
    wrapper.className = 'mt-2 d-flex gap-3 align-items-center flex-wrap';
    wrapper.style.cssText = 'font-size:0.8rem; color:var(--text-muted);';
    wrapper.innerHTML = `
        <span>Equals:</span>
        <span id="convAcre">— acres</span>
        <span>|</span>
        <span id="convSqft">— sq.ft</span>
        <span>|</span>
        <span id="convSqm">— sq.m</span>
    `;
    sizeInput.parentNode.insertAdjacentElement('afterend', wrapper);

    sizeInput.addEventListener('input', updateConverter);

    function updateConverter() {
        const sqyd = parseFloat(sizeInput.value) || 0;
        document.getElementById('convAcre').textContent = (sqyd / 4840).toFixed(4) + ' acres';
        document.getElementById('convSqft').textContent = Math.round(sqyd * 9).toLocaleString('en-IN') + ' sq.ft';
        document.getElementById('convSqm').textContent  = (sqyd * 0.836127).toFixed(1) + ' sq.m';
    }
}


/* ─────────────────────────────────────────────────────────
   LIVE PRICE ESTIMATE  (shows rough estimate as user fills form)
   Updates a small indicator on the predict form.
───────────────────────────────────────────────────────── */
// Rough base rates per type for the client-side hint only (not authoritative)
const CLIENT_BASE_RATES = {
    residential:  4000,
    commercial:   7000,
    agricultural: 800,
    industrial:   5500,
};
const FACILITY_BONUSES = { school: 200, hospital: 250, market: 300, highway: 180 };
const TYPE_MULT = { residential: 1.0, commercial: 1.65, agricultural: 0.45, industrial: 1.35 };

function updateLiveEstimate() {
    const sizeInput = document.querySelector('input[name="land_size"]');
    const typeSelect = document.querySelector('select[name="land_type"]');
    const distInput  = document.querySelector('input[name="distance_from_city"]');
    const liveBox    = document.getElementById('liveEstimate');
    if (!sizeInput || !typeSelect || !liveBox) return;

    const size = parseFloat(sizeInput.value) || 0;
    const type = typeSelect.value || 'residential';
    const dist = parseFloat(distInput ? distInput.value : 5) || 5;
    const roadYes = document.querySelector('input[name="road_access"][value="yes"]');
    const hasRoad = roadYes ? roadYes.checked : true;

    if (size <= 0) { liveBox.style.display = 'none'; return; }

    let base = CLIENT_BASE_RATES[type] || 4000;
    let bonus = 0;

    document.querySelectorAll('.fac-check:checked').forEach(cb => {
        bonus += FACILITY_BONUSES[cb.value] || 0;
    });
    if (hasRoad) bonus += 350;
    const penalty = dist * 150;
    const ppsqy   = Math.max((base + bonus - penalty) * (TYPE_MULT[type] || 1), 500);
    const total   = Math.round(size * ppsqy);

    liveBox.style.display = 'block';
    liveBox.innerHTML = `<i class="bi bi-lightning-fill me-1" style="color:var(--gold);"></i>
        Quick estimate: <strong style="color:var(--gold);">₹${total.toLocaleString('en-IN')}</strong>
        <span style="color:var(--text-muted); font-size:0.78rem; margin-left:6px;">(submit for full analysis)</span>`;
}

function initLivePriceEstimate() {
    const form = document.querySelector('form[action*="result"]');
    if (!form) return;

    // Inject live estimate box after the submit button (inside form)
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) {
        const box = document.createElement('div');
        box.id = 'liveEstimate';
        box.className = 'text-center mt-3 small p-2 rounded';
        box.style.cssText = 'display:none; background:rgba(201,168,76,0.08); border:1px solid rgba(201,168,76,0.2);';
        submitBtn.parentNode.insertAdjacentElement('afterend', box);
    }

    // Wire up all form fields to recalculate
    ['input[name="land_size"]', 'select[name="land_type"]', 'input[name="distance_from_city"]'].forEach(sel => {
        const el = document.querySelector(sel);
        if (el) el.addEventListener('input', updateLiveEstimate);
    });
    document.querySelectorAll('input[name="road_access"]').forEach(r => {
        r.addEventListener('change', updateLiveEstimate);
    });
}


/* ─────────────────────────────────────────────────────────
   ANIMATED NUMBER COUNTERS  (home page stats)
   Counts up from 0 to target value on page load.
───────────────────────────────────────────────────────── */
function initCounterAnimation() {
    const counters = document.querySelectorAll('.stat-number');
    if (!counters.length) return;

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            const el       = entry.target;
            const rawText  = el.textContent.trim();
            // Only animate purely numeric content
            const target   = parseInt(rawText.replace(/[^0-9]/g, ''), 10);
            if (isNaN(target) || target === 0) return;

            observer.unobserve(el);
            let current  = 0;
            const step   = Math.max(1, Math.floor(target / 40));
            const prefix = rawText.includes('₹') ? '₹' : '';
            const suffix = rawText.includes('+') ? '+' : '';

            const timer = setInterval(function () {
                current = Math.min(current + step, target);
                el.textContent = prefix + current.toLocaleString('en-IN') + suffix;
                if (current >= target) clearInterval(timer);
            }, 30);
        });
    }, { threshold: 0.3 });

    counters.forEach(el => observer.observe(el));
}


/* ─────────────────────────────────────────────────────────
   NAVBAR ACTIVE LINK HIGHLIGHTING
───────────────────────────────────────────────────────── */
function initNavHighlight() {
    const path = window.location.pathname;
    document.querySelectorAll('.navbar .nav-link').forEach(function (link) {
        const href = link.getAttribute('href');
        if (!href) return;
        // Exact match OR starts-with for sub-pages
        if (href === path || (href !== '/' && path.startsWith(href))) {
            link.style.color = 'var(--text)';
            link.style.background = 'var(--dark-3)';
        }
    });
}
