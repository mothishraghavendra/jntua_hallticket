 (function () {
      // State
      let photoPreference = null; // null | 'yes' | 'no'
      let uploadedPhotoDataUrl = null;
      let generatedPdfUrl = null;

      // Elements
      const formView = document.getElementById('formView');
      const ticketView = document.getElementById('ticketView');
      const hallTicketForm = document.getElementById('hallTicketForm');
      const validationBox = document.getElementById('validationBox');
      const validationText = document.getElementById('validationText');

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

      const subjectsGrid = document.getElementById('subjectsGrid');
      const photoYesBtn = document.getElementById('photoYesBtn');
      const photoNoBtn = document.getElementById('photoNoBtn');
      const photoUploadContainer = document.getElementById('photoUploadContainer');
      const photoFileInput = document.getElementById('photoFileInput');
      const photoPreviewWrapper = document.getElementById('photoPreviewWrapper');
      const photoPreviewImg = document.getElementById('photoPreviewImg');
      const generateBtn = document.getElementById('generateBtn');

      const editDetailsBtn = document.getElementById('editDetailsBtn');
      const printTicketBtn = document.getElementById('printTicketBtn');
      const ticketPdfPreview = document.getElementById('ticketPdfPreview');
      const resetFormBtn = document.getElementById('resetFormBtn');

      // The PDF template has twelve subject positions.
      for (let i = 1; i <= 12; i++) {
        const wrapper = document.createElement('div');
        wrapper.className = 'flex items-center gap-3';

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

        wrapper.appendChild(numBadge);
        wrapper.appendChild(input);
        subjectsGrid.appendChild(wrapper);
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

      // 2. Segmented Selection Handlers (Exam Type & Gender)
      document.querySelectorAll('#examTypeGroup button').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#examTypeGroup button').forEach((b) => b.classList.remove('is-selected'));
          btn.classList.add('is-selected');
          examTypeValue.value = btn.getAttribute('data-exam-type');
          clearFeedback();
        });
      });

      document.querySelectorAll('#genderGroup button').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#genderGroup button').forEach((b) => b.classList.remove('is-selected'));
          btn.classList.add('is-selected');
          genderValue.value = btn.getAttribute('data-gender');
          clearFeedback();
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
        photoYesBtn.classList.add('is-selected');
        photoNoBtn.classList.remove('is-selected');
        photoUploadContainer.classList.remove('hidden');
        clearFeedback();
        updateGenerateButtonState();
      });

      photoNoBtn.addEventListener('click', () => {
        photoPreference = 'no';
        photoNoBtn.classList.add('is-selected');
        photoYesBtn.classList.remove('is-selected');
        photoUploadContainer.classList.add('hidden');
        clearFeedback();
        updateGenerateButtonState();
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

      // 4. Generate the PDF from the backend and preview those exact bytes.
      hallTicketForm.addEventListener('submit', async (e) => {
        e.preventDefault();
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
        if (photoPreference === 'yes' && photoFileInput.files[0]) {
          formData.append('photo', photoFileInput.files[0]);
        }

        generateBtn.disabled = true;
        generateBtn.textContent = 'Generating PDF...';
        try {
          const response = await fetch('/api/v1/hallticket/generate', {
            method: 'POST',
            body: formData
          });
          if (!response.ok) {
            const errorPayload = await response.json();
            const details = errorPayload.detail;
            const message = Array.isArray(details)
              ? details.map((issue) => `${issue.loc?.at(-1) || 'Form'}: ${issue.msg}`).join(' ')
              : details || 'PDF generation failed.';
            throw new Error(message);
          }

          const pdfBlob = await response.blob();
          if (!pdfBlob.type.includes('application/pdf')) {
            throw new Error('The server response was not a PDF.');
          }
          if (generatedPdfUrl) URL.revokeObjectURL(generatedPdfUrl);
          generatedPdfUrl = URL.createObjectURL(pdfBlob);
          ticketPdfPreview.src = generatedPdfUrl;
          formView.classList.add('hidden');
          ticketView.classList.remove('hidden');
          window.scrollTo({ top: 0, behavior: 'smooth' });
        } catch (error) {
          showFeedback(error.message || 'PDF generation failed. Please try again.');
        } finally {
          generateBtn.textContent = 'Generate Hall Ticket';
          updateGenerateButtonState();
        }
      });

      // Edit Details & Print Actions
      editDetailsBtn.addEventListener('click', () => {
        ticketView.classList.add('hidden');
        formView.classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });

      printTicketBtn.addEventListener('click', () => {
        ticketPdfPreview.contentWindow.print();
      });

      // Reset Form Handler
      resetFormBtn.addEventListener('click', () => {
        clearFeedback();
        hallTicketForm.reset();
        examTypeValue.value = '';
        genderValue.value = '';
        photoPreference = null;
        uploadedPhotoDataUrl = null;
        if (generatedPdfUrl) {
          URL.revokeObjectURL(generatedPdfUrl);
          generatedPdfUrl = null;
        }
        ticketPdfPreview.removeAttribute('src');

        document.querySelectorAll('#examTypeGroup button, #genderGroup button').forEach((b) => {
          b.classList.remove('is-selected');
        });

        photoYesBtn.classList.remove('is-selected');
        photoNoBtn.classList.remove('is-selected');
        photoUploadContainer.classList.add('hidden');
        photoPreviewWrapper.classList.add('hidden');
        photoPreviewImg.removeAttribute('src');
        generateBtn.disabled = true;

        ticketView.classList.add('hidden');
        formView.classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    })();