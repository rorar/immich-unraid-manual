/**
 * Zoom and move every Mermaid diagram, with touch, mouse, trackpad, keyboard and buttons.
 *
 * On the page, one finger and the mouse wheel still scroll the page. Two fingers,
 * Ctrl + wheel and a pinch on the trackpad zoom. The large view covers the whole
 * window. It also uses the fullscreen mode of the browser if there is one. iPhones have none.
 *
 * Tests: scripts/dev/test_diagram.py
 */
(function () {
  "use strict";

  var MAX_ZOOM = 8;
  var TAP_ZOOM = 3;
  var BUTTON_ZOOM = 1.5;
  var KEY_STEP = 60;

  function button(className, text, label, onClick) {
    var el = document.createElement("button");
    el.type = "button";
    el.className = "diagram-button " + className;
    el.textContent = text;
    if (label) el.setAttribute("aria-label", label);
    el.addEventListener("click", onClick);
    return el;
  }

  function createViewer(source) {
    var viewer = document.createElement("div");
    viewer.className = "diagram";
    var stage = document.createElement("div");
    stage.className = "diagram-stage";
    stage.tabIndex = 0;
    stage.setAttribute("role", "group");
    stage.setAttribute("aria-label", "Diagram. Plus and minus zoom, arrow keys move, 0 resets.");
    source.replaceWith(viewer);
    stage.appendChild(source);
    viewer.appendChild(stage);

    var dialog = null;
    var spacer = null;
    var center = { x: 0.5, y: 0.5 }; // part of the diagram in the middle of the stage, from 0 to 1
    var layoutWidth = "";
    var fit = 1; // scale at which the whole diagram is visible
    var scale = 1;
    var x = 0;
    var y = 0;

    // The theme replaces the element when it draws the diagram, so always look it up
    function content() {
      return stage.firstElementChild;
    }

    function zoomed() {
      return scale > fit * 1.001;
    }

    function limit(value, size, room) {
      // In the large view, the diagram always covers the center. So it cannot get lost,
      // and the point between two fingers never slips. On the page, no empty border appears.
      if (dialog) return Math.min(room / 2, Math.max(room / 2 - size, value));
      return Math.min(0, Math.max(room - size, value));
    }

    function show(newScale, newX, newY, smooth) {
      var el = content();
      var width = el.offsetWidth;
      var height = el.offsetHeight;
      scale = Math.min(fit * MAX_ZOOM, Math.max(fit, newScale));
      if (zoomed()) {
        x = limit(newX, width * scale, stage.clientWidth);
        y = limit(newY, height * scale, stage.clientHeight);
      } else {
        x = (stage.clientWidth - width * scale) / 2;
        y = (stage.clientHeight - height * scale) / 2;
      }
      center = { x: (stage.clientWidth / 2 - x) / (width * scale), y: (stage.clientHeight / 2 - y) / (height * scale) };
      viewer.classList.toggle("diagram--smooth", !!smooth);
      viewer.classList.toggle("diagram--zoomed", zoomed());
      var plain = !dialog && !zoomed();
      el.style.transform = plain ? "" : "translate(" + x + "px," + y + "px) scale(" + scale + ")";
    }

    function reset(smooth) {
      show(fit, 0, 0, smooth);
    }

    /** Zoom so that the point px, py of the stage stays where it is. */
    function zoomAt(px, py, newScale, smooth) {
      newScale = Math.min(fit * MAX_ZOOM, Math.max(fit, newScale));
      var ratio = newScale / scale;
      show(newScale, px - (px - x) * ratio, py - (py - y) * ratio, smooth);
    }

    function zoomCenter(factor) {
      zoomAt(stage.clientWidth / 2, stage.clientHeight / 2, scale * factor, true);
    }

    function toggleZoom(point) {
      if (zoomed()) reset(true);
      else zoomAt(point.x, point.y, fit * TAP_ZOOM, true);
    }

    function pointOf(event) {
      var box = stage.getBoundingClientRect();
      return { x: event.clientX - box.left, y: event.clientY - box.top };
    }

    /** A new size of the window or the diagram: fit again, and keep the zoom and the place of the reader. */
    function resize() {
      var el = content();
      if (!el || !el.offsetWidth || !el.offsetHeight) return;
      var zoom = scale / fit;
      var middle = center;
      if (dialog) el.style.width = layoutWidth; // keeps the layout of the diagram
      fit = dialog ? Math.min(stage.clientWidth / el.offsetWidth, stage.clientHeight / el.offsetHeight) : 1;
      show(
        zoom * fit,
        stage.clientWidth / 2 - middle.x * el.offsetWidth * zoom * fit,
        stage.clientHeight / 2 - middle.y * el.offsetHeight * zoom * fit
      );
    }

    // ---- Touch ----

    var gesture = null;
    var lastTap = null;

    function startGesture(event) {
      var touches = event.touches;
      gesture = null;
      if (touches.length > 2 || !touches.length) return;
      var a = pointOf(touches[0]);
      gesture = { fingers: touches.length, scale: scale, x: x, y: y, center: a, moved: false };
      if (touches.length === 2) {
        var b = pointOf(touches[1]);
        gesture.center = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
        gesture.distance = Math.max(1, Math.hypot(a.x - b.x, a.y - b.y));
      }
    }

    /** Leave a gesture to the browser: it scrolls the page, or zooms out if the page itself is zoomed. */
    function belongsToPage(dx, dy) {
      var pageZoomed = !!window.visualViewport && window.visualViewport.scale > 1.01;
      if (gesture.fingers === 2) return pageZoomed; // otherwise the reader cannot zoom the page out again
      if (dialog) return pageZoomed && !zoomed();
      if (!zoomed()) return true;
      var el = content();
      // At the border of the diagram, a finger scrolls the page
      if (Math.abs(dy) >= Math.abs(dx)) return dy > 0 ? y >= -0.5 : y <= stage.clientHeight - el.offsetHeight * scale + 0.5;
      return dx > 0 ? x >= -0.5 : x <= stage.clientWidth - el.offsetWidth * scale + 0.5;
    }

    stage.addEventListener("touchstart", function (event) {
      if (event.touches.length > 1) lastTap = null;
      startGesture(event);
    }, { passive: true });

    stage.addEventListener("touchmove", function (event) {
      if (!gesture || event.touches.length !== gesture.fingers) return;
      var a = pointOf(event.touches[0]);
      var center = a;
      var newScale = gesture.scale;
      if (gesture.fingers === 2) {
        var b = pointOf(event.touches[1]);
        center = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
        newScale = gesture.scale * Math.hypot(a.x - b.x, a.y - b.y) / gesture.distance;
      }
      var dx = center.x - gesture.center.x;
      var dy = center.y - gesture.center.y;
      if (!gesture.moved) {
        if (gesture.fingers === 1 && Math.hypot(dx, dy) < 4) {
          // Too short to be a movement. But Safari starts to scroll the page if this event passes.
          if (event.cancelable && (dx || dy) && !belongsToPage(dx, dy)) event.preventDefault();
          return;
        }
        if (!event.cancelable || belongsToPage(dx, dy)) {
          gesture = null;
          return;
        }
        gesture.moved = true;
      }
      if (event.cancelable) event.preventDefault();
      newScale = Math.min(fit * MAX_ZOOM, Math.max(fit, newScale));
      var ratio = newScale / gesture.scale;
      show(newScale, center.x - (gesture.center.x - gesture.x) * ratio, center.y - (gesture.center.y - gesture.y) * ratio);
    }, { passive: false });

    stage.addEventListener("touchend", function (event) {
      var tap = gesture && gesture.fingers === 1 && !gesture.moved && !event.touches.length;
      if (tap) {
        var point = pointOf(event.changedTouches[0]);
        var isDouble = lastTap && event.timeStamp - lastTap.time < 350 && Math.hypot(point.x - lastTap.x, point.y - lastTap.y) < 30;
        lastTap = isDouble ? null : { time: event.timeStamp, x: point.x, y: point.y };
        if (isDouble) {
          event.preventDefault(); // otherwise the browser also reports a double click
          toggleZoom(point);
        }
      } else {
        lastTap = null;
      }
      startGesture(event);
    });

    stage.addEventListener("touchcancel", function () {
      gesture = null;
      lastTap = null;
    });

    // ---- Mouse and trackpad ----

    stage.addEventListener("wheel", function (event) {
      var unit = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? stage.clientHeight : 1;
      if (event.ctrlKey || event.metaKey) {
        // Browsers report a pinch on the trackpad as Ctrl + wheel, with small steps
        event.preventDefault();
        var step = Math.max(-25, Math.min(25, event.deltaY * unit));
        var point = pointOf(event);
        zoomAt(point.x, point.y, scale * Math.exp(-step / 100));
      } else if (dialog) {
        event.preventDefault();
        if (zoomed()) show(scale, x - event.deltaX * unit, y - event.deltaY * unit);
      }
    }, { passive: false });

    // Safari on a Mac reports a pinch on the trackpad with its own events
    var pinch = null;
    stage.addEventListener("gesturestart", function (event) {
      if (gesture) return;
      event.preventDefault();
      pinch = { scale: scale, point: pointOf(event) };
    });
    stage.addEventListener("gesturechange", function (event) {
      if (!pinch || gesture) return;
      event.preventDefault();
      zoomAt(pinch.point.x, pinch.point.y, pinch.scale * event.scale);
    });
    stage.addEventListener("gestureend", function () {
      pinch = null;
    });

    var drag = null;
    stage.addEventListener("pointerdown", function (event) {
      if (event.pointerType !== "mouse" || event.button !== 0 || !zoomed()) return;
      drag = { x: x - event.clientX, y: y - event.clientY };
      stage.setPointerCapture(event.pointerId);
      viewer.classList.add("diagram--drag");
    });
    stage.addEventListener("pointermove", function (event) {
      if (drag) show(scale, drag.x + event.clientX, drag.y + event.clientY);
    });
    stage.addEventListener("lostpointercapture", function () {
      drag = null;
      viewer.classList.remove("diagram--drag");
    });
    stage.addEventListener("dblclick", function (event) {
      toggleZoom(pointOf(event));
    });

    // ---- Keyboard ----

    var ARROWS = { ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    stage.addEventListener("keydown", function (event) {
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      var arrow = ARROWS[event.key];
      if (event.key === "+" || event.key === "=") zoomCenter(BUTTON_ZOOM);
      else if (event.key === "-") zoomCenter(1 / BUTTON_ZOOM);
      else if (event.key === "0") reset(true);
      else if (arrow && zoomed()) show(scale, x + arrow[0] * KEY_STEP, y + arrow[1] * KEY_STEP, true);
      else return;
      event.preventDefault();
    });

    // ---- Large view ----

    function open() {
      var box = viewer.getBoundingClientRect();
      spacer = document.createElement("div");
      spacer.style.height = box.height + "px"; // the page must not jump
      viewer.replaceWith(spacer);
      layoutWidth = box.width + "px";
      dialog = document.createElement("dialog");
      dialog.className = "diagram-dialog";
      dialog.setAttribute("aria-label", "Diagram");
      dialog.appendChild(viewer);
      spacer.after(dialog);
      dialog.addEventListener("close", closed);
      dialog.showModal();
      scale = fit;
      resize();
      stage.focus();
      var enter = viewer.requestFullscreen || viewer.webkitRequestFullscreen;
      var result = enter && enter.call(viewer);
      if (result) result.catch(function () {}); // the dialog covers the window anyway
    }

    function close() {
      if (dialog) dialog.close();
    }

    function closed() {
      if (fullscreenElement() === viewer) leaveFullscreen();
      content().style.width = "";
      spacer.replaceWith(viewer);
      dialog.remove();
      dialog = spacer = gesture = null;
      fit = 1;
      reset();
      openButton.focus({ preventScroll: true });
    }

    function leaveFullscreen() {
      (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    }

    function fullscreenElement() {
      return document.fullscreenElement || document.webkitFullscreenElement;
    }

    // Esc and the back button of a phone only leave the fullscreen mode, so close the dialog too
    var wasFullscreen = false;
    function onFullscreen() {
      var isFullscreen = !!dialog && fullscreenElement() === viewer;
      if (wasFullscreen && !isFullscreen) close();
      wasFullscreen = isFullscreen;
      if (!dialog && fullscreenElement() === viewer) leaveFullscreen(); // closed before the change was finished
    }
    document.addEventListener("fullscreenchange", onFullscreen);
    document.addEventListener("webkitfullscreenchange", onFullscreen);

    // ---- Buttons ----

    var bar = document.createElement("div");
    bar.className = "diagram-bar";
    var openButton = button("diagram-open", "\u2922 Fullscreen", "", open);
    bar.append(
      button("diagram-out", "\u2212", "Zoom out", function () { zoomCenter(1 / BUTTON_ZOOM); }),
      button("diagram-in", "+", "Zoom in", function () { zoomCenter(BUTTON_ZOOM); }),
      button("diagram-reset", "Reset", "", function () { reset(true); }),
      openButton,
      button("diagram-close", "\u2715 Close", "", close)
    );
    var hint = document.createElement("span");
    hint.className = "diagram-hint";
    bar.appendChild(hint); // the text is in extra.css, because it depends on the input device
    viewer.appendChild(bar);

    // Very old browsers have no large view
    openButton.hidden = !window.HTMLDialogElement || !HTMLDialogElement.prototype.showModal;

    if (window.ResizeObserver) new ResizeObserver(resize).observe(stage);
    else window.addEventListener("resize", resize);
    new MutationObserver(resize).observe(stage, { childList: true }); // the theme has drawn the diagram
  }

  // This runs before the theme draws the diagrams. The theme then replaces the element inside the viewer.
  document.querySelectorAll("pre.mermaid, div.mermaid").forEach(createViewer);
})();
