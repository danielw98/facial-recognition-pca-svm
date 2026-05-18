@echo off
REM Wrapper for VS Code Manim Sideview extension.
REM
REM The extension invokes <manimPath> [-ql] FILE SCENE. With plain manim.exe,
REM manim_slides post-processing (Slide._save_slides -> concatenate_video_files
REM -> PyAV mux) fails with errno 22 ArgumentError on Windows for slides that
REM use next_slide() splits.
REM
REM This wrapper routes the same CLI through `manim-slides render` instead,
REM which uses manim-slides's own video pipeline and works correctly.
REM
REM Pointed at by .vscode/settings.json -> manim-sideview.defaultManimPath.

manim-slides render %*
