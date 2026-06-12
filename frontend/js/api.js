// 与 Python 后端的通信桥梁
var apiBridge = window.pywebview ? window.pywebview.api : null;

window.addEventListener('pywebviewready', function() {
    apiBridge = window.pywebview.api;
    window.apiBridge = apiBridge; // 确保内联事件可以直接访问
    if (window.checkApiKey) {
        window.checkApiKey();
    }
});
