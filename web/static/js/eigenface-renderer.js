/**
 * eigenface-renderer.js
 *
 * Handles all Canvas rendering for the eigenface visualizer.
 * Draws grayscale images from Float32 pixel arrays using ImageData.
 *
 * Why Canvas: we need pixel-level control over a 37x50 image.
 * putImageData is a single GPU upload and runs in < 1ms for this size.
 */

var EigenfaceRenderer = (function () {
    var _mean = null;         // Float32Array, length d
    var _comps = null;        // Array of Float32Arrays, each length d
    var _imgW = 37;
    var _imgH = 50;
    var _imageData = null;    // Reused ImageData to avoid GC pressure

    /**
     * Initialize with data from the API response.
     * @param {number[]} meanFace  - flat array of d float values in [0,1]
     * @param {number[][]} components - array of n flat arrays, each d floats
     * @param {number[]} imageShape  - [h, w]
     */
    function init(meanFace, components, imageShape) {
        _imgH = imageShape[0];
        _imgW = imageShape[1];
        _mean = new Float32Array(meanFace);
        _comps = components.map(function (c) { return new Float32Array(c); });
    }

    /**
     * Render reconstructed face to canvas given coefficient array.
     * face = mean + sum(alpha_i * component_i), clamped to [0, 255].
     *
     * @param {HTMLCanvasElement} canvas
     * @param {number[]} alphas - coefficient for each component
     */
    function render(canvas, alphas) {
        var ctx = canvas.getContext("2d");
        var d = _mean.length;

        if (!_imageData || _imageData.width !== _imgW || _imageData.height !== _imgH) {
            _imageData = ctx.createImageData(_imgW, _imgH);
        }

        var data = _imageData.data;
        var n = Math.min(alphas.length, _comps.length);

        for (var j = 0; j < d; j++) {
            var val = _mean[j];
            for (var i = 0; i < n; i++) {
                val += alphas[i] * _comps[i][j];
            }
            // Clamp to [0,1] then scale to [0,255]
            var byte = Math.max(0, Math.min(255, Math.round(val * 255)));
            var idx = j * 4;
            data[idx]     = byte;
            data[idx + 1] = byte;
            data[idx + 2] = byte;
            data[idx + 3] = 255;
        }

        ctx.putImageData(_imageData, 0, 0);
    }

    /**
     * Render a single eigenface (component) to a thumbnail canvas.
     * Components have values outside [0,1] so we normalize to [min, max].
     *
     * @param {HTMLCanvasElement} canvas
     * @param {number} componentIdx
     */
    function renderEigenface(canvas, componentIdx) {
        var comp = _comps[componentIdx];
        if (!comp) return;

        var ctx = canvas.getContext("2d");
        var imgData = ctx.createImageData(_imgW, _imgH);
        var d = comp.length;

        // Normalize to [0, 255]
        var min = comp[0], max = comp[0];
        for (var j = 0; j < d; j++) {
            if (comp[j] < min) min = comp[j];
            if (comp[j] > max) max = comp[j];
        }
        var range = max - min || 1;

        var data = imgData.data;
        for (var j = 0; j < d; j++) {
            var byte = Math.round(((comp[j] - min) / range) * 255);
            var idx = j * 4;
            data[idx] = data[idx + 1] = data[idx + 2] = byte;
            data[idx + 3] = 255;
        }
        ctx.putImageData(imgData, 0, 0);
    }

    /**
     * Render the mean face to a canvas (all alphas = 0 state).
     * @param {HTMLCanvasElement} canvas
     */
    function renderMean(canvas) {
        render(canvas, []);
    }

    return { init: init, render: render, renderEigenface: renderEigenface, renderMean: renderMean };
})();
