document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const fileNameDisplay = document.getElementById('fileName');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const messageArea = document.getElementById('messageArea');

    // Drag and Drop events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, unhighlight, false);
    });

    function highlight(e) {
        uploadArea.classList.add('dragover');
    }

    function unhighlight(e) {
        uploadArea.classList.remove('dragover');
    }

    uploadArea.addEventListener('drop', handleDrop, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    fileInput.addEventListener('change', function () {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            if (file.name.endsWith('.xlsx')) {
                fileNameDisplay.textContent = file.name;
                analyzeBtn.disabled = false;
                messageArea.textContent = '';
                messageArea.className = 'message-area';
                // Store file in input if it came from drop
                if (fileInput.files.length === 0 || fileInput.files[0] !== file) {
                    // We can't programmatically set file input files for security, 
                    // so we'll just use a FormData object when sending.
                    // But for the "Browse" button consistency, we can't easily sync them.
                    // We will store the dropped file in a variable.
                    window.droppedFile = file;
                }
            } else {
                showError('Please upload a valid .xlsx file');
                analyzeBtn.disabled = true;
            }
        }
    }

    analyzeBtn.addEventListener('click', async () => {
        const file = window.droppedFile || fileInput.files[0];
        if (!file) return;

        analyzeBtn.classList.add('loading');
        analyzeBtn.disabled = true;
        messageArea.textContent = 'Processing...';
        messageArea.className = 'message-area';

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'Analysis.xlsx';
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                a.remove();

                showSuccess('Analysis complete! Downloading file...');
            } else {
                const errorText = await response.text();
                showError(`Error: ${errorText}`);
            }
        } catch (error) {
            showError('An error occurred during processing.');
            console.error(error);
        } finally {
            analyzeBtn.classList.remove('loading');
            analyzeBtn.disabled = false;
        }
    });

    function showError(msg) {
        messageArea.textContent = msg;
        messageArea.className = 'message-area message-error';
    }

    function showSuccess(msg) {
        messageArea.textContent = msg;
        messageArea.className = 'message-area message-success';
    }
});
