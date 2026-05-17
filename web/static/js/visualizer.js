/**
 * visualizer.js
 *
 * Orchestrator for the interactive eigenface visualizer.
 * Fetches data from /api/eigenfaces-data, initializes EigenfaceRenderer
 * and SliderPanel, binds all button/dropdown events.
 */

(function () {
    "use strict";

    var _data = null;           // API response
    var _animating = false;
    var _animFrame = null;

    // DOM elements resolved after page load
    var mainCanvas, loadingEl, errorEl, controlsEl,
        sliderContainer, personSelect, varianceBar, variancePct,
        btnReset, btnRandom, btnAnimate;

    document.addEventListener("DOMContentLoaded", function () {
        mainCanvas    = document.getElementById("main-canvas");
        loadingEl     = document.getElementById("viz-loading");
        errorEl       = document.getElementById("viz-error");
        controlsEl    = document.getElementById("viz-controls");
        sliderContainer = document.getElementById("slider-container");
        personSelect  = document.getElementById("person-select");
        varianceBar   = document.getElementById("variance-bar");
        variancePct   = document.getElementById("variance-pct");
        btnReset      = document.getElementById("btn-reset");
        btnRandom     = document.getElementById("btn-random");
        btnAnimate    = document.getElementById("btn-animate");

        _fetchData();
    });

    function _fetchData() {
        fetch("/api/eigenfaces-data")
            .then(function (r) {
                if (!r.ok) return r.json().then(function (e) { throw new Error(e.error || r.status); });
                return r.json();
            })
            .then(_onDataReady)
            .catch(function (err) {
                loadingEl.style.display = "none";
                errorEl.style.display = "block";
                errorEl.textContent = "Eroare: " + err.message;
            });
    }

    function _onDataReady(data) {
        _data = data;
        loadingEl.style.display = "none";
        controlsEl.style.display = "";

        // Set canvas dimensions
        mainCanvas.width  = data.image_shape[1];
        mainCanvas.height = data.image_shape[0];

        // Initialize renderer
        EigenfaceRenderer.init(data.mean_face, data.components, data.image_shape);

        // Initialize sliders
        SliderPanel.init(
            sliderContainer,
            data.components.length,
            data.explained_variance_ratio,
            data.samples,
            data.image_shape,
            _onSliderChange
        );

        // Render eigenface thumbnails
        var thumbs = SliderPanel.getThumbnailCanvases();
        for (var i = 0; i < thumbs.length; i++) {
            EigenfaceRenderer.renderEigenface(thumbs[i], i);
        }

        // Populate person dropdown
        personSelect.innerHTML = '<option value="">-- Alege persoana --</option>';
        data.samples.forEach(function (s, idx) {
            var opt = document.createElement("option");
            opt.value = idx;
            opt.textContent = s.name;
            personSelect.appendChild(opt);
        });

        // Render mean face as initial state
        EigenfaceRenderer.renderMean(mainCanvas);
        _updateVarianceBar(new Array(data.components.length).fill(0));

        // Bind events
        btnReset.addEventListener("click", function () {
            _stopAnimation();
            SliderPanel.reset();
        });

        btnRandom.addEventListener("click", function () {
            _stopAnimation();
            _setRandomFace();
        });

        btnAnimate.addEventListener("click", function () {
            if (_animating) { _stopAnimation(); }
            else            { _startAnimation(); }
        });

        personSelect.addEventListener("change", function () {
            _stopAnimation();
            var idx = parseInt(this.value);
            if (isNaN(idx)) { SliderPanel.reset(); return; }
            var coeffs = data.samples[idx].coefficients;
            // Pad with zeros if fewer coefficients than sliders
            var padded = coeffs.slice(0, data.components.length);
            while (padded.length < data.components.length) padded.push(0);
            SliderPanel.setAlphas(padded);
        });
    }

    function _onSliderChange(alphas) {
        EigenfaceRenderer.render(mainCanvas, alphas);
        _updateVarianceBar(alphas);
    }

    function _updateVarianceBar(alphas) {
        if (!_data) return;
        // Cumulative variance for components with nonzero alpha
        var cumVar = 0;
        for (var i = 0; i < alphas.length; i++) {
            if (Math.abs(alphas[i]) > 1e-6) {
                cumVar += (_data.explained_variance_ratio[i] || 0);
            }
        }
        var pct = Math.min(100, (cumVar * 100)).toFixed(1);
        varianceBar.style.width = pct + "%";
        variancePct.textContent = pct + "%";
    }

    function _setRandomFace() {
        if (!_data) return;
        var alphas = _data.explained_variance_ratio.map(function (_, i) {
            // Random within ±2 * typical range for this component
            // Use sample data to estimate scale
            var vals = _data.samples.map(function (s) {
                return Math.abs(s.coefficients[i] || 0);
            });
            var scale = Math.max.apply(null, vals) * 1.2 || 1.0;
            return (Math.random() * 2 - 1) * scale;
        });
        SliderPanel.setAlphas(alphas);
    }

    /** Progressive build animation: add one eigenface at a time. */
    function _startAnimation() {
        if (_animating) return;
        _animating = true;
        btnAnimate.dataset.state = "running";

        // Start from mean face
        var alphas = new Array(_data.components.length).fill(0);
        SliderPanel.setAlphas(alphas);

        // Use currently selected person, or pick a random one
        var target = null;
        if (_data.samples.length > 0) {
            var selIdx = parseInt(personSelect.value);
            var targetIdx = isNaN(selIdx)
                ? Math.floor(Math.random() * _data.samples.length)
                : selIdx;
            target = _data.samples[targetIdx].coefficients;
            personSelect.value = targetIdx;
        }

        var step = 0;
        var totalSteps = _data.components.length;
        var delay = 180; // ms per eigenface

        function tick() {
            if (!_animating || step >= totalSteps) {
                _stopAnimation();
                return;
            }
            // Enable one more eigenface
            if (target) {
                alphas[step] = target[step] || 0;
            } else {
                // No target: sweep through a sinusoidal pattern
                alphas[step] = Math.sin(step * 0.7) * 1.5;
            }
            SliderPanel.setAlphas(alphas);
            step++;
            _animFrame = setTimeout(tick, delay);
        }

        tick();
    }

    function _stopAnimation() {
        _animating = false;
        if (_animFrame) { clearTimeout(_animFrame); _animFrame = null; }
        if (btnAnimate) btnAnimate.dataset.state = "idle";
    }
})();
