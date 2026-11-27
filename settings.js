// 设置在首屏绘制前生效，localStorage禁用时仍可阅读。
try{document.documentElement.dataset.theme=localStorage.getItem('communication-theme')||'light';document.documentElement.dataset.font=localStorage.getItem('communication-font')||'normal';}catch{}
