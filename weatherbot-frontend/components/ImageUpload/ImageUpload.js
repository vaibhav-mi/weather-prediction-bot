/**
 * components/ImageUpload/ImageUpload.js
 * Drag-and-drop + click-to-browse image uploader.
 * Calls POST /api/predict and updates store with result.
 * Also responds to wb:manualPredict event from Header.
 */

import { setState, setNested } from '../../utils/store.js';
import { postPredict } from '../../services/api.js';

export function ImageUpload(container) {
  container.innerHTML = `
    <div class="section-title">Upload Image to Predict</div>

    <div class="upload-zone" id="uploadZone" role="button" tabindex="0"
         aria-label="Upload image for weather prediction">
      <input type="file" id="fileInput" accept="image/jpeg,image/png,image/webp,image/bmp"
             class="sr-only" aria-label="Select image file"/>
      <img id="uploadPreview" class="upload-zone__preview" alt="Uploaded image preview" hidden/>
      <div class="upload-zone__placeholder" id="uploadPlaceholder">
        <div class="upload-zone__icon" aria-hidden="true">📷</div>
        <p class="upload-zone__text">Drop an image or click to browse</p>
        <p class="upload-zone__hint font-mono">JPG · PNG · WEBP · BMP — max 10MB</p>
      </div>
    </div>

    <div class="upload-zone__actions">
      <button class="btn btn--primary" id="predictBtn" disabled>
        <span id="predictBtnSpinner" class="spinner" style="display:none;width:14px;height:14px;"></span>
        <span id="predictBtnText">Select an Image First</span>
      </button>
      <button class="btn btn--ghost" id="clearBtn" disabled>Clear</button>
    </div>

    <div class="error-banner" id="uploadError" style="display:none;margin-top:12px;"></div>
  `;

  const zone        = container.querySelector('#uploadZone');
  const fileInput   = container.querySelector('#fileInput');
  const preview     = container.querySelector('#uploadPreview');
  const placeholder = container.querySelector('#uploadPlaceholder');
  const predictBtn  = container.querySelector('#predictBtn');
  const clearBtn    = container.querySelector('#clearBtn');
  const btnSpinner  = container.querySelector('#predictBtnSpinner');
  const btnText     = container.querySelector('#predictBtnText');
  const errEl       = container.querySelector('#uploadError');

  let selectedFile = null;

  // Click to open file dialog
  zone.addEventListener('click', () => fileInput.click());
  zone.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') fileInput.click(); });

  fileInput.addEventListener('change', e => selectFile(e.target.files[0]));

  // Drag and drop
  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('upload-zone--drag'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('upload-zone--drag'));
  zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.classList.remove('upload-zone--drag');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) selectFile(file);
  });

  function selectFile(file) {
    if (!file) return;
    selectedFile = file;
    const reader = new FileReader();
    reader.onload = ev => {
      preview.src = ev.target.result;
      preview.hidden = false;
      placeholder.style.display = 'none';
    };
    reader.readAsDataURL(file);
    predictBtn.disabled = false;
    clearBtn.disabled   = false;
    btnText.textContent = 'Predict Weather';
    errEl.style.display = 'none';
  }

  clearBtn.addEventListener('click', () => {
    selectedFile = null;
    fileInput.value = '';
    preview.hidden = true;
    placeholder.style.display = '';
    predictBtn.disabled = true;
    clearBtn.disabled   = true;
    btnText.textContent = 'Select an Image First';
    errEl.style.display = 'none';
  });

  async function runPredict() {
    if (!selectedFile) return;
    predictBtn.disabled = true;
    btnSpinner.style.display = 'inline-block';
    btnText.textContent = 'Predicting…';
    errEl.style.display = 'none';

    try {
      const data = await postPredict(selectedFile);
      setState({ latestPrediction: data });
      // Scroll to top of dashboard
      document.querySelector('.page-content')?.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (e) {
      errEl.style.display = 'block';
      errEl.textContent   = `Prediction failed: ${e.message}`;
    } finally {
      predictBtn.disabled = false;
      btnSpinner.style.display = 'none';
      btnText.textContent = 'Predict Weather';
    }
  }

  predictBtn.addEventListener('click', runPredict);

  // Listen for manual predict trigger from Header
  document.addEventListener('wb:manualPredict', () => {
    if (selectedFile) runPredict();
    else {
      errEl.style.display = 'block';
      errEl.textContent   = 'Please upload an image first.';
    }
  });
}
