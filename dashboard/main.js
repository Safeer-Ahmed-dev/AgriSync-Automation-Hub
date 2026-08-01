document.addEventListener('DOMContentLoaded', () => {
  const dropZone = document.getElementById('drop-zone');
  const dropText = document.getElementById('drop-text');
  const fileInput = document.getElementById('file-input');
  const fileListContainer = document.getElementById('file-list-container');
  const fileList = document.getElementById('uploaded-files-list');
  const stagedCount = document.getElementById('staged-count');
  
  const runPipelineBtn = document.getElementById('run-pipeline-btn');
  const viewPdfBtn = document.getElementById('view-pdf-btn');
  const refreshCatalogBtn = document.getElementById('refresh-catalog-btn');
  const catalogGrid = document.getElementById('catalog-grid');


  const modalOverlay = document.getElementById('modal-overlay');
  const modalTitle = document.getElementById('modal-title');
  const modalBody = document.getElementById('modal-body');
  const modalIcon = document.getElementById('modal-icon');
  const modalCloseBtn = document.getElementById('modal-close-btn');

  let stagedFilesList = [];


  function showModal(title, message, icon = 'ℹ️') {
    modalTitle.innerText = title;
    modalBody.innerText = message;
    modalIcon.innerText = icon;
    modalOverlay.classList.add('active');
  }

  modalCloseBtn.addEventListener('click', () => {
    modalOverlay.classList.remove('active');
  });


  viewPdfBtn.addEventListener('click', () => {
    window.open('/processed.pdf', '_blank');
  });


  fetchHealthStatus();
  fetchCatalog();
  setInterval(fetchHealthStatus, 10000);


  dropZone.addEventListener('click', () => fileInput.click());
  dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.style.borderColor = '#10b981'; });
  dropZone.addEventListener('dragleave', () => { dropZone.style.borderColor = '#334155'; });
  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = '#334155';
    handleFileUpload(e.dataTransfer.files);
  });
  fileInput.addEventListener('change', () => handleFileUpload(fileInput.files));


  async function handleFileUpload(files) {
    if (files.length === 0) return;
    
    const formData = new FormData();
    for (let file of files) {
      formData.append('files', file);
      stagedFilesList.push(file);
    }

    try {
      const response = await fetch('/api/upload', { method: 'POST', body: formData });
      const res = await response.json();


      dropZone.classList.add('compact');
      dropText.innerHTML = 'Add more files or <strong>browse</strong>';
      renderStagedFiles();

      showModal('Files Staged', `${files.length} file(s) uploaded successfully and ready for processing.`, '📁');
    } catch (err) {
      showModal('Upload Error', 'Failed to upload files: ' + err.message, '⚠️');
    }
  }

  function renderStagedFiles() {
    fileListContainer.style.display = 'block';
    stagedCount.innerText = stagedFilesList.length;

    fileList.innerHTML = stagedFilesList.map(f => `
      <li class="file-item">
        <span class="file-name" title="${f.name}">📄 ${f.name}</span>
        <span class="file-size">${(f.size / 1024).toFixed(1)} KB</span>
      </li>
    `).join('');
  }

  runPipelineBtn.addEventListener('click', async () => {
    runPipelineBtn.disabled = true;
    runPipelineBtn.innerText = 'Executing Pipeline...';

    showModal('Pipeline Execution Started', 'Processing TIFF images, updating catalog, and compiling PDF report...', '⏳');

    try {
      const response = await fetch('/api/run-pipeline', { method: 'POST' });
      const res = await response.json();

      if (res.status === 'success') {
        viewPdfBtn.disabled = false;
        viewPdfBtn.title = "Click to view generated PDF report";

        showModal('Pipeline Completed!', `Successfully processed supplier data and added ${res.added_count} items. Generated PDF report is now ready to view.`, '✅');
        fetchCatalog();
      } else {
        showModal('Pipeline Error', res.message, '⚠️');
      }
    } catch (err) {
      showModal('Execution Failed', err.message, '⚠️');
    } finally {
      runPipelineBtn.disabled = false;
      runPipelineBtn.innerText = 'Run Automation Pipeline';
    }
  });


  async function fetchCatalog() {
    try {
      const res = await fetch('/fruits/');
      const fruits = await res.json();
      
      if (fruits.length === 0) {
        catalogGrid.innerHTML = '<p class="empty-state">No products uploaded yet.</p>';
        return;
      }

      catalogGrid.innerHTML = fruits.map(f => `
        <div class="fruit-card">
          <img src="/supplier-data/images/${f.image_name}" alt="${f.name}" onerror="this.src='https://via.placeholder.com/600x400?text=Fruit+Image'">
          <div class="fruit-card-body">
            <h3>${f.name}</h3>
            <span class="weight-tag">${f.weight} lbs</span>
            <p>${f.description}</p>
          </div>
        </div>
      `).join('');
    } catch (err) {
      console.error('Error fetching catalog:', err);
    }
  }

  refreshCatalogBtn.addEventListener('click', () => {
    fetchCatalog();
    showModal('Catalog Refreshed', 'Latest fruit catalog reloaded successfully.');
  });


  async function fetchHealthStatus() {
    try {
      const res = await fetch('/api/health');
      const data = await res.json();

      updateBadge('cpu-val', 'cpu-badge', `${data.cpu_pct}%`, data.cpu_ok);
      updateBadge('disk-val', 'disk-badge', `${data.disk_free_pct}%`, data.disk_ok);
      updateBadge('mem-val', 'mem-badge', `${data.mem_avail_mb} MB`, data.mem_ok);
      updateBadge('host-val', 'host-badge', data.localhost_ok ? '127.0.0.1' : 'Unresolved', data.localhost_ok);
    } catch (err) {
      console.error('Health check failed:', err);
    }
  }

  function updateBadge(valId, badgeId, text, isOk) {
    document.getElementById(valId).innerText = text;
    const badge = document.getElementById(badgeId);
    badge.innerText = isOk ? 'Healthy' : 'Warning';
    badge.className = `badge ${isOk ? 'ok' : 'err'}`;
  }
});
