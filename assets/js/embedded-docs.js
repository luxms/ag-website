// An embedded page has less space because the gateway keeps its own sidebar.
if (window.self !== window.top) {
  document.documentElement.classList.add('embedded-docs');
  window.matchMedia('(min-width: 768px)').addEventListener('change', function (event) {
    if (event.matches && typeof window.closeMobileSidebar === 'function') {
      window.closeMobileSidebar();
    }
  });
}
