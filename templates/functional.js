 (function () {
  const DRAFT_KEY = 'hallticket_draft_v1';
  let saveTimer;

  window.addEventListener('load', () => window.Telegram?.WebApp?.ready());

      // State
      let photoPreference = null; // null | 'yes' | 'no'
      let uploadedPhotoDataUrl = null;
      let subjectObserver = null;
      let generationController = null;
      const subjectRowsByNumber = new Map();

      // Elements
      const formView = document.getElementById('formView');
      const hallTicketForm = document.getElementById('hallTicketForm');
      const validationBox = document.getElementById('validationBox');
      const validationText = document.getElementById('validationText');
      const draftStatus = document.getElementById('draftStatus');

      const branchSelect = document.getElementById('branchSelect');
      const yearSelect = document.getElementById('yearSelect');
      const semesterSelect = document.getElementById('semesterSelect');
      const regulationSelect = document.getElementById('regulationSelect');
      const examMonthInput = document.getElementById('examMonthInput');
      const studentNameInput = document.getElementById('studentNameInput');
      const fatherNameInput = document.getElementById('fatherNameInput');
      const hallTicketNumberInput = document.getElementById('hallTicketInput');
      const examTypeValue = document.getElementById('examTypeValue');
      const genderValue = document.getElementById('genderValue');
      const photoPreferenceValue = document.getElementById('photoPreferenceValue');

      const subjectsGrid = document.getElementById('subjectsGrid');
      const photoYesBtn = document.getElementById('photoYesBtn');
      const photoNoBtn = document.getElementById('photoNoBtn');
      const photoUploadContainer = document.getElementById('photoUploadContainer');
      const photoFileInput = document.getElementById('photoFileInput');
      const photoPreviewWrapper = document.getElementById('photoPreviewWrapper');
      const photoPreviewImg = document.getElementById('photoPreviewImg');
      const generateBtn = document.getElementById('generateBtn');
      const downloadStatus = document.getElementById('downloadStatus');
      const resetFormBtn = document.getElementById('resetFormBtn');

      function setSubjectGridPosition(row, number) {
        row.style.setProperty('--subject-grid-row', (number - 1) % 6 + 1);
        row.style.setProperty('--subject-grid-column', Math.floor((number - 1) / 6) + 1);
      }

      // The PDF template has twelve subject positions.
      for (let i = 1; i <= 12; i++) {
        const wrapper = document.createElement('div');
        wrapper.className = 'subject-row flex items-center gap-3';
        wrapper.dataset.subjectNumber = i;
        setSubjectGridPosition(wrapper, i);

        const numberInput = document.createElement('input');
        numberInput.type = 'hidden';
        numberInput.value = i;
        numberInput.dataset.subjectField = 'number';

        const numBadge = document.createElement('span');
        numBadge.className = 'w-6 text-right text-[13px] font-medium text-[#5C5E62] shrink-0';
        numBadge.textContent = i < 10 ? `0${i}` : `${i}`;

        const input = document.createElement('input');
        input.type = 'text';
        input.id = `subject_${i}`;
        input.name = `subject_${i}`;
        input.className = 'tesla-input';
        input.placeholder = `Subject ${i} name`;
        input.autocomplete = 'off';
        input.dataset.subjectField = 'name';

        wrapper.append(numberInput, numBadge, input);
        subjectRowsByNumber.set(i, { numberInput, nameInput: input });
        subjectsGrid.appendChild(wrapper);
      }

      function addSubjectRow(number, name = '') {
        const wrapper = document.createElement('div');
        wrapper.className = 'subject-row flex items-center gap-3';
        wrapper.dataset.subjectNumber = number;
        setSubjectGridPosition(wrapper, number);

        const numberInput = document.createElement('input');
        numberInput.type = 'hidden';
        numberInput.value = number;
        numberInput.dataset.subjectField = 'number';

        const numBadge = document.createElement('span');
        numBadge.className = 'w-6 text-right text-[13px] font-medium text-[#5C5E62] shrink-0';
        numBadge.textContent = number < 10 ? `0${number}` : `${number}`;

        const input = document.createElement('input');
        input.type = 'text';
        input.id = `subject_${number}`;
        input.name = `subject_${number}`;
        input.className = 'tesla-input';
        input.placeholder = `Subject ${number} name`;
        input.autocomplete = 'off';
        input.value = name;
        input.dataset.subjectField = 'name';

        wrapper.append(numberInput, numBadge, input);
        subjectRowsByNumber.set(number, { numberInput, nameInput: input });
        subjectsGrid.appendChild(wrapper);
      }

      function buildDefaultSubjectRows() {
        subjectsGrid.replaceChildren();
        subjectRowsByNumber.clear();
        for (let number = 1; number <= 12; number++) {
          addSubjectRow(number);
        }
      }

      const draftFieldElements = [...hallTicketForm.querySelectorAll('input, select, textarea')]
        .filter((element) => element.type !== 'file' && !element.dataset.subjectField && (element.name || element.id));

      function saveDraft() {
        clearTimeout(saveTimer);
        saveTimer = setTimeout(() => {
          const fields = {};
          draftFieldElements.forEach((element) => {
            const key = element.name || element.id;
            if (element.type === 'radio') {
              if (element.checked) fields[key] = element.value;
            } else if (element.type === 'checkbox') {
              fields[key] = element.checked;
            } else {
              fields[key] = element.value;
            }
          });

          const subjects = [...subjectRowsByNumber.values()].map((row, index) => ({
            number: Number(row.numberInput.value) || index + 1,
            name: row.nameInput.value || ''
          }));

          try {
            localStorage.setItem(DRAFT_KEY, JSON.stringify({ fields, subjects }));
          } catch (error) {
            console.warn('Unable to save hall ticket draft.', error);
          }
        }, 200);
      }

      function restoreDraft() {
        let saved;
        try {
          saved = JSON.parse(localStorage.getItem(DRAFT_KEY) || 'null');
        } catch (error) {
          console.warn('Unable to read hall ticket draft.', error);
          return;
        }
        if (!saved) return;

        Object.entries(saved.fields || {}).forEach(([key, value]) => {
          const radios = hallTicketForm.querySelectorAll(`input[type="radio"][name="${CSS.escape(key)}"]`);
          if (radios.length) {
            radios.forEach((radio) => { radio.checked = radio.value === value; });
            return;
          }

          const element = hallTicketForm.querySelector(`[name="${CSS.escape(key)}"], #${CSS.escape(key)}`);
          if (!element || element.type === 'file') return;
          if (element.type === 'checkbox') element.checked = Boolean(value);
          else element.value = value;
        });

        if (Array.isArray(saved.subjects)) {
          subjectsGrid.replaceChildren();
          subjectRowsByNumber.clear();
          saved.subjects.forEach((subject, index) => {
            const number = Number(subject.number) || index + 1;
            addSubjectRow(number, subject.name || '');
          });
        }

        photoPreference = photoPreferenceValue.value || null;
        photoYesBtn.classList.toggle('is-selected', photoPreference === 'yes');
        photoNoBtn.classList.toggle('is-selected', photoPreference === 'no');
        photoUploadContainer.classList.toggle('hidden', photoPreference !== 'yes');
        document.querySelectorAll('#examTypeGroup button').forEach((button) => {
          button.classList.toggle('is-selected', button.dataset.examType === examTypeValue.value);
        });
        document.querySelectorAll('#genderGroup button').forEach((button) => {
          button.classList.toggle('is-selected', button.dataset.gender === genderValue.value);
        });
        updateGenerateButtonState();
        draftStatus.classList.remove('hidden');
      }

      // Helper: Show/Hide inline feedback message
      function showFeedback(message) {
        validationText.textContent = message;
        validationBox.classList.remove('hidden');
        validationBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }

      function clearFeedback() {
        validationBox.classList.add('hidden');
        validationText.textContent = '';
      }

      function getDownloadFilename(contentDisposition, hallTicketNumber) {
        const encodedFilename = contentDisposition?.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
        if (encodedFilename) {
          try {
            return decodeURIComponent(encodedFilename.replace(/^"|"$/g, ''));
          } catch {
            return encodedFilename.replace(/^"|"$/g, '');
          }
        }

        const filename = contentDisposition?.match(/filename\s*=\s*(?:"([^"]+)"|([^;]+))/i);
        return filename?.[1] || filename?.[2]?.trim() || `hallticket_${hallTicketNumber}.pdf`;
      }

      function downloadPdf(pdfBlob, filename) {
        const downloadUrl = URL.createObjectURL(pdfBlob);
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = filename;
        link.hidden = true;
        document.body.appendChild(link);
        try {
          link.click();
        } finally {
          link.remove();
          URL.revokeObjectURL(downloadUrl);
        }
      }

      // 2. Segmented Selection Handlers (Exam Type & Gender)
      document.querySelectorAll('#examTypeGroup button').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#examTypeGroup button').forEach((b) => b.classList.remove('is-selected'));
          btn.classList.add('is-selected');
          examTypeValue.value = btn.getAttribute('data-exam-type');
          clearFeedback();
          saveDraft();
        });
      });

      document.querySelectorAll('#genderGroup button').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#genderGroup button').forEach((b) => b.classList.remove('is-selected'));
          btn.classList.add('is-selected');
          genderValue.value = btn.getAttribute('data-gender');
          clearFeedback();
          saveDraft();
        });
      });

      // 3. Photograph Preference Toggle & Enable Logic
      function updateGenerateButtonState() {
        if (photoPreference === 'no') {
          generateBtn.disabled = false;
        } else if (photoPreference === 'yes') {
          generateBtn.disabled = !uploadedPhotoDataUrl;
        } else {
          generateBtn.disabled = true;
        }
      }

      photoYesBtn.addEventListener('click', () => {
        photoPreference = 'yes';
        photoPreferenceValue.value = 'yes';
        photoYesBtn.classList.add('is-selected');
        photoNoBtn.classList.remove('is-selected');
        photoUploadContainer.classList.remove('hidden');
        clearFeedback();
        updateGenerateButtonState();
        saveDraft();
      });

      photoNoBtn.addEventListener('click', () => {
        photoPreference = 'no';
        photoPreferenceValue.value = 'no';
        photoNoBtn.classList.add('is-selected');
        photoYesBtn.classList.remove('is-selected');
        photoUploadContainer.classList.add('hidden');
        clearFeedback();
        updateGenerateButtonState();
        saveDraft();
      });

      // Handle File Upload & Image Preview
      photoFileInput.addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) {
          uploadedPhotoDataUrl = null;
          photoPreviewWrapper.classList.add('hidden');
          updateGenerateButtonState();
          return;
        }

        if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) {
          showFeedback('Please select a valid image file (JPG, PNG, or WebP).');
          photoFileInput.value = '';
          return;
        }

        const reader = new FileReader();
        reader.onload = function (event) {
          uploadedPhotoDataUrl = event.target.result;
          photoPreviewImg.src = uploadedPhotoDataUrl;
          photoPreviewWrapper.classList.remove('hidden');
          clearFeedback();
          updateGenerateButtonState();
        };
        reader.readAsDataURL(file);
      });

      // Format YYYY-MM to "Month YYYY"
      function formatExamMonth(ymValue) {
        if (!ymValue) return '';
        const [year, month] = ymValue.split('-');
        const date = new Date(Number(year), Number(month) - 1, 1);
        return date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
      }

      // 4. Generate and immediately download the backend PDF.
      hallTicketForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (generationController) return;
        clearFeedback();

        const branch = branchSelect.value;
        const year = yearSelect.value;
        const semester = semesterSelect.value;
        const regulation = regulationSelect.value;
        const examMonth = examMonthInput.value;
        const examType = examTypeValue.value;
        const studentName = studentNameInput.value.trim();
        const fatherName = fatherNameInput.value.trim();
        const hallTicketNumber = hallTicketNumberInput.value.trim();
        const gender = genderValue.value;

        const subjects = [];
        for (let i = 1; i <= 12; i++) {
          const val = document.getElementById(`subject_${i}`).value.trim();
          if (val) subjects.push({ number: i, name: val });
        }

        // Validate essential fields
        if (!branch) return showFeedback('Please select a Branch.');
        if (!year) return showFeedback('Please select the Year (I - IV).');
        if (!semester) return showFeedback('Please select the Semester (I - II).');
        if (!regulation) return showFeedback('Please select a Regulation.');
        if (!examMonth) return showFeedback('Please select the Month and Year of Examination.');
        if (!examType) return showFeedback('Please select an Examination Type.');
        if (!studentName) return showFeedback('Please enter the Student Name.');
        if (!fatherName) return showFeedback("Please enter the Father's Name.");
        if (!hallTicketNumber) return showFeedback('Please enter the Hall Ticket Number.');
        if (hallTicketNumber.length > 10) return showFeedback('Hall Ticket Number must be 10 characters or fewer.');
        if (!gender) return showFeedback('Please select Gender (M or F).');
        if (subjects.length === 0) return showFeedback('Please enter at least one subject name.');
        if (photoPreference === null) return showFeedback('Please choose whether you want an image on the Hall Ticket.');
        if (photoPreference === 'yes' && !uploadedPhotoDataUrl) {
          return showFeedback('Please upload a candidate photograph or select "No".');
        }

        const payload = {
          student: {
            hall_ticket: hallTicketNumber,
            name: studentName,
            father_name: fatherName,
            gender: gender === 'M' ? 'Male' : 'Female',
            type: examType,
            regulation
          },
          academic: { branch, year, semester },
          examination: { month_year: formatExamMonth(examMonth) },
          subjects,
          certificate: { name: studentName, date: examMonth.split('-')[0] }
        };
        const formData = new FormData();
        formData.append('payload', JSON.stringify(payload));
        const chatId = window.Telegram?.WebApp?.initDataUnsafe?.user?.id;
        if (chatId) formData.append('chatId', String(chatId));
        if (photoPreference === 'yes' && photoFileInput.files[0]) {
          formData.append('photo', photoFileInput.files[0]);
        }

        generateBtn.disabled = true;
        generateBtn.textContent = 'Generating PDF...';
        downloadStatus.textContent = 'Generating your hall ticket PDF...';
        const controller = new AbortController();
        generationController = controller;
        let downloadCompleted = false;
        try {
          const response = await fetch('/api/v1/hallticket/generate', {
            method: 'POST',
            body: formData,
            signal: controller.signal
          });
          if (!response.ok) {
            const errorPayload = await response.json();
            const details = errorPayload.detail;
            const message = Array.isArray(details)
              ? details.map((issue) => `${issue.loc?.at(-1) || 'Form'}: ${issue.msg}`).join(' ')
              : details || 'PDF generation failed.';
            throw new Error(message);
          }

          if (chatId) {
            await response.json();
            window.Telegram.WebApp.close();
            return;
          }

          const responseBlob = await response.blob();
          const pdfBlob = new Blob([responseBlob], { type: 'application/pdf' });
          if (!responseBlob.size || (responseBlob.type && !responseBlob.type.includes('application/pdf'))) {
            throw new Error('The server response was not a PDF.');
          }
          const filename = getDownloadFilename(
            response.headers.get('Content-Disposition'),
            hallTicketNumber
          );
          downloadPdf(pdfBlob, filename);
          downloadCompleted = true;
          downloadStatus.textContent = `Download started: ${filename}`;
          generateBtn.textContent = 'Download Complete';
        } catch (error) {
          if (error.name !== 'AbortError') {
            downloadStatus.textContent = 'PDF generation or download failed.';
            showFeedback(error.message || 'PDF generation failed. Please try again.');
          }
        } finally {
          if (generationController === controller) {
            generationController = null;
            updateGenerateButtonState();
            if (downloadCompleted) {
              window.setTimeout(() => {
                generateBtn.textContent = 'Generate Hall Ticket';
              }, 1800);
            } else {
              generateBtn.textContent = 'Generate Hall Ticket';
            }
          }
        }
      });

      // Reset Form Handler
      resetFormBtn.addEventListener('click', () => {
        if (!window.confirm('Clear all saved details and reset the form?')) return;

        if (generationController) {
          generationController.abort();
          generationController = null;
        }
        if (subjectObserver) subjectObserver.disconnect();
        clearTimeout(saveTimer);
        localStorage.removeItem(DRAFT_KEY);
        clearFeedback();
        hallTicketForm.reset();
        examTypeValue.value = '';
        genderValue.value = '';
        photoPreference = null;
        uploadedPhotoDataUrl = null;
        draftStatus.classList.add('hidden');
        downloadStatus.textContent = '';

        document.querySelectorAll('#examTypeGroup button, #genderGroup button').forEach((b) => {
          b.classList.remove('is-selected');
        });

        photoYesBtn.classList.remove('is-selected');
        photoNoBtn.classList.remove('is-selected');
        photoUploadContainer.classList.add('hidden');
        photoPreviewWrapper.classList.add('hidden');
        photoPreviewImg.removeAttribute('src');
        photoFileInput.value = '';
        generateBtn.disabled = true;
        buildDefaultSubjectRows();

        formView.classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
        if (subjectObserver) {
          subjectObserver.observe(subjectsGrid, { childList: true });
        }
      });

      document.addEventListener('DOMContentLoaded', () => {
        restoreDraft();
        const saveFormChange = (event) => {
          if (event.target.type !== 'file' && event.target.matches('input, select, textarea')) {
            saveDraft();
          }
        };
        hallTicketForm.addEventListener('input', saveFormChange);
        hallTicketForm.addEventListener('change', saveFormChange);
        subjectsGrid.addEventListener('subject-add', saveDraft);
        subjectsGrid.addEventListener('subject-remove', saveDraft);
        subjectObserver = new MutationObserver(() => {
          subjectRowsByNumber.clear();
          subjectsGrid.querySelectorAll('.subject-row').forEach((row, index) => {
            subjectRowsByNumber.set(Number(row.dataset.subjectNumber) || index + 1, {
              numberInput: row.querySelector('[data-subject-field="number"]'),
              nameInput: row.querySelector('[data-subject-field="name"]')
            });
          });
          saveDraft();
        });
        subjectObserver.observe(subjectsGrid, { childList: true });
      });

      window.addEventListener('pagehide', () => {
        if (generationController) generationController.abort();
      });
    })();