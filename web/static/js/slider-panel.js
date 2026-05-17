/**
 * slider-panel.js
 *
 * Creates and manages the eigenface coefficient sliders.
 * Each slider row contains: eigenface thumbnail, PC label,
 * variance %, range input, and numeric value display.
 */

var SliderPanel = (function () {
    var _container = null;
    var _sliders = [];          // Array of <input type="range"> elements
    var _valueLabels = [];      // Numeric displays for each slider
    var _thumbCanvases = [];    // Thumbnail canvases for each eigenface
    var _ranges = [];           // [{min, max}] per component
    var _onChange = null;

    /**
     * Build the slider panel inside containerElement.
     *
     * @param {HTMLElement} container
     * @param {number} nSliders
     * @param {number[]} varianceRatios - explained variance ratio per component
     * @param {Array} sampleCoeffs     - used to calibrate slider ranges
     * @param {number[]} imageShape    - [h, w]
     * @param {function} onChange      - called with current alpha array on every input
     */
    function init(container, nSliders, varianceRatios, sampleCoeffs, imageShape, onChange) {
        _container = container;
        _onChange = onChange;
        _sliders = [];
        _valueLabels = [];
        _thumbCanvases = [];
        _ranges = [];
        _container.innerHTML = "";

        for (var i = 0; i < nSliders; i++) {
            _buildSliderRow(i, varianceRatios[i] || 0, sampleCoeffs, imageShape);
        }
    }

    function _buildSliderRow(i, varianceRatio, sampleCoeffs, imageShape) {
        // Calibrate slider range from sample coefficient values
        var colVals = sampleCoeffs.map(function (s) { return s.coefficients[i] || 0; });
        var absMax = Math.max(Math.abs(Math.min.apply(null, colVals)),
                              Math.abs(Math.max.apply(null, colVals)));
        absMax = Math.max(absMax * 1.5, 1.0);
        _ranges.push({ min: -absMax, max: absMax });

        var row = document.createElement("div");
        row.className = "slider-row";
        row.dataset.index = i;

        // Thumbnail canvas (shows eigenface)
        var thumb = document.createElement("canvas");
        thumb.width  = imageShape[1];
        thumb.height = imageShape[0];
        thumb.className = "eigenface-thumb";
        thumb.title = "PC " + (i + 1);
        _thumbCanvases.push(thumb);

        // PC label + variance
        var label = document.createElement("div");
        label.className = "slider-label";
        label.innerHTML =
            "<span class='pc-label'>PC " + (i + 1) + "</span>" +
            "<span class='var-pct'>" + (varianceRatio * 100).toFixed(1) + "%</span>";

        // Range input
        var input = document.createElement("input");
        input.type  = "range";
        input.min   = _ranges[i].min;
        input.max   = _ranges[i].max;
        input.step  = (_ranges[i].max - _ranges[i].min) / 200;
        input.value = 0;
        input.className = "form-range slider-input";
        _sliders.push(input);

        // Value display
        var valDisplay = document.createElement("span");
        valDisplay.className = "slider-value";
        valDisplay.textContent = "0.00";
        _valueLabels.push(valDisplay);

        input.addEventListener("input", function () {
            var idx = _sliders.indexOf(this);
            _valueLabels[idx].textContent = parseFloat(this.value).toFixed(2);
            _onChange && _onChange(getAlphas());
        });

        row.appendChild(thumb);
        row.appendChild(label);
        row.appendChild(input);
        row.appendChild(valDisplay);
        _container.appendChild(row);
    }

    /** Return current alpha values for all sliders. */
    function getAlphas() {
        return _sliders.map(function (s) { return parseFloat(s.value); });
    }

    /**
     * Set all slider values programmatically and trigger a render.
     * @param {number[]} alphas - length must match number of sliders
     */
    function setAlphas(alphas) {
        for (var i = 0; i < _sliders.length; i++) {
            var val = alphas[i] !== undefined ? alphas[i] : 0;
            _sliders[i].value = val;
            _valueLabels[i].textContent = val.toFixed(2);
        }
        _onChange && _onChange(getAlphas());
    }

    /** Reset all sliders to zero (shows mean face). */
    function reset() {
        setAlphas(new Array(_sliders.length).fill(0));
    }

    /** Return thumbnail canvases so caller can render eigenfaces into them. */
    function getThumbnailCanvases() {
        return _thumbCanvases;
    }

    return { init: init, getAlphas: getAlphas, setAlphas: setAlphas,
             reset: reset, getThumbnailCanvases: getThumbnailCanvases };
})();
