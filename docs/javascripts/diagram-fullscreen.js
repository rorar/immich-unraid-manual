/**
 * Mermaid Diagram Fullscreen Viewer
 *
 * Adds a Fullscreen button below every diagram. A click wraps the
 * .mermaid element in a temporary fullscreen container
 * with a close button. On exit, the element is moved back.
 *
 * Zoom: browser native (Ctrl+/- or pinch on mobile).
 * Exit: Close button, Esc key, or browser fullscreen controls.
 * iPhones cannot show a part of a page in fullscreen, so they get no button.
 */

function openMermaidFullscreen(btnEl) {
  "use strict";

  var el = btnEl.previousElementSibling;
  while (el && !(el.classList && el.classList.contains("mermaid"))) {
    el = el.previousElementSibling;
  }
  if (!el) return;

  // Remember position for restoring later
  var originalParent = el.parentNode;
  var originalNext = el.nextSibling;

  // Build fullscreen wrapper
  var wrapper = document.createElement("div");
  wrapper.className = "mermaid-fs-wrapper";

  var closeBtn = document.createElement("button");
  closeBtn.className = "mermaid-close-btn";
  closeBtn.setAttribute("aria-label", "Close fullscreen");
  closeBtn.textContent = "\u2715 Close";
  closeBtn.addEventListener("click", function () {
    if (document.exitFullscreen) document.exitFullscreen();
    else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
  });

  // Move .mermaid into wrapper, add close button
  wrapper.appendChild(closeBtn);
  originalParent.insertBefore(wrapper, originalNext);
  wrapper.appendChild(el);

  // Enter fullscreen on the wrapper
  var fsMethod = wrapper.requestFullscreen || wrapper.webkitRequestFullscreen;
  if (fsMethod) {
    fsMethod.call(wrapper).catch(function () {
      // Fullscreen failed — restore DOM
      originalParent.insertBefore(el, wrapper);
      originalParent.removeChild(wrapper);
    });
  }

  // Restore DOM when exiting fullscreen
  function onFsChange() {
    var fsEl = document.fullscreenElement || document.webkitFullscreenElement;
    if (!fsEl) {
      originalParent.insertBefore(el, wrapper);
      if (wrapper.parentNode) wrapper.parentNode.removeChild(wrapper);
      document.removeEventListener("fullscreenchange", onFsChange);
      document.removeEventListener("webkitfullscreenchange", onFsChange);
    }
  }
  document.addEventListener("fullscreenchange", onFsChange);
  document.addEventListener("webkitfullscreenchange", onFsChange);
}

/**
 * Add the button below every diagram that does not have one yet.
 *
 * The theme takes the class "mermaid" away while it draws a diagram. So look
 * for diagrams at once, before the theme starts, and again when all is loaded.
 */
function addFullscreenButtons() {
  "use strict";

  if (!document.fullscreenEnabled && !document.webkitFullscreenEnabled) return;

  document.querySelectorAll("pre.mermaid, div.mermaid").forEach(function (el) {
    var next = el.nextElementSibling;
    if (next && next.classList.contains("mermaid-expand-btn")) return;

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "mermaid-expand-btn";
    btn.textContent = "\u2922 Fullscreen";
    btn.addEventListener("click", function () {
      openMermaidFullscreen(btn);
    });
    el.insertAdjacentElement("afterend", btn);
  });
}

addFullscreenButtons();
window.addEventListener("load", addFullscreenButtons);
