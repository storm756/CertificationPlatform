// Direct certificates: post the next issuing round by itself (see apps/certificates/direct.py).
document.querySelectorAll('form[data-auto-submit]').forEach((form) => {
  form.querySelector('button').disabled = true;
  setTimeout(() => form.submit(), 300);
});
