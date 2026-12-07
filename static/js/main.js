// JobConnect Client-Side Interactivity & Validation

document.addEventListener('DOMContentLoaded', () => {
  // 1. Live client-side validation for resume file inputs (.pdf, .doc, .docx, <= 5 MB)
  const allowedExtensions = ['.pdf', '.doc', '.docx'];
  const maxFileBytes = 5 * 1024 * 1024;

  document.querySelectorAll('input[type="file"]').forEach((fileInput) => {
    fileInput.addEventListener('change', (event) => {
      const input = event.target;
      const feedbackId = input.dataset.feedbackTarget;
      const feedbackEl = feedbackId ? document.getElementById(feedbackId) : null;

      if (!input.files || input.files.length === 0) {
        if (feedbackEl) feedbackEl.textContent = '';
        input.setCustomValidity('');
        return;
      }

      const file = input.files[0];
      const fileName = file.name.toLowerCase();
      const hasValidExt = allowedExtensions.some((ext) => fileName.endsWith(ext));

      if (!hasValidExt) {
        const msg = 'Invalid format. Please choose a PDF, DOC, or DOCX file.';
        input.setCustomValidity(msg);
        if (feedbackEl) {
          feedbackEl.textContent = msg;
          feedbackEl.className = 'small text-danger mt-1';
        }
        return;
      }

      if (file.size > maxFileBytes) {
        const msg = 'File is too large. Maximum allowed size is 5 MB.';
        input.setCustomValidity(msg);
        if (feedbackEl) {
          feedbackEl.textContent = msg;
          feedbackEl.className = 'small text-danger mt-1';
        }
        return;
      }

      input.setCustomValidity('');
      if (feedbackEl) {
        const sizeKb = Math.round(file.size / 1024);
        feedbackEl.textContent = `Selected: ${file.name} (${sizeKb} KB)`;
        feedbackEl.className = 'small text-success mt-1';
      }
    });
  });

  // 2. Toggle custom resume upload field on the Job Application form
  const useProfileCheckbox = document.getElementById('id_use_profile_resume');
  const customResumeWrapper = document.getElementById('custom-resume-wrapper');
  if (useProfileCheckbox && customResumeWrapper) {
    const syncResumeVisibility = () => {
      if (useProfileCheckbox.checked) {
        customResumeWrapper.classList.add('opacity-75');
      } else {
        customResumeWrapper.classList.remove('opacity-75');
      }
    };
    syncResumeVisibility();
    useProfileCheckbox.addEventListener('change', syncResumeVisibility);
  }

  // 3. Confirmation prompt for forms with data-confirm attribute
  document.querySelectorAll('form[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      const message = form.getAttribute('data-confirm') || 'Are you sure?';
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  // 4. Auto-dismiss non-error flash messages after 6 seconds
  document.querySelectorAll('.alert.auto-dismiss').forEach((alertEl) => {
    setTimeout(() => {
      const bsAlert = window.bootstrap?.Alert?.getOrCreateInstance(alertEl);
      if (bsAlert) {
        bsAlert.close();
      }
    }, 6000);
  });
});
