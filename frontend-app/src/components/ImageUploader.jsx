import { useRef, useState } from 'react';
import { AlertCircle, CheckCircle2, Image as ImageIcon, RefreshCw, Trash2, UploadCloud } from 'lucide-react';
import Button from './Button';
import { formatFileSize } from '../utils/storage';

const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/webp'];
const ALLOWED_EXTENSIONS = /\.(png|jpe?g|webp)$/i;
const MAX_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB

/**
 * Reusable drag-and-drop and file-picker image uploader with validation and preview card.
 */
export default function ImageUploader({ environment, onSelectEnvironment, onRemoveEnvironment }) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState('');

  const processFile = (file) => {
    if (!file) return;
    setError('');

    const isValidType = ALLOWED_TYPES.includes(file.type) || ALLOWED_EXTENSIONS.test(file.name);
    if (!isValidType) {
      setError('Unsupported file format. Please upload a PNG, JPG, JPEG, or WEBP image.');
      return;
    }

    if (file.size > MAX_SIZE_BYTES) {
      setError(`File exceeds the 10 MB limit (${formatFileSize(file.size)}). Please choose a smaller image.`);
      return;
    }

    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = typeof reader.result === 'string' ? reader.result : '';
      if (!dataUrl) {
        setError('Could not read the selected image file.');
        return;
      }

      const img = new Image();
      img.onload = () => {
        onSelectEnvironment({
          dataUrl,
          fileName: file.name,
          fileSize: file.size,
          fileType: file.type || 'image/*',
          width: img.naturalWidth,
          height: img.naturalHeight,
          isDefault: false,
          initializedAt: new Date().toISOString(),
        });
      };
      img.onerror = () => {
        setError('The selected file appears corrupted or is not a valid image.');
      };
      img.src = dataUrl;
    };
    reader.onerror = () => {
      setError('Failed to read file from disk. Please try again.');
    };
    reader.readAsDataURL(file);
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    processFile(file);
    event.target.value = '';
  };

  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (!isDragging) setIsDragging(true);
  };

  const handleDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
    const file = event.dataTransfer.files?.[0];
    processFile(file);
  };

  const openFilePicker = () => {
    fileInputRef.current?.click();
  };

  return (
    <div>
      <input
        ref={fileInputRef}
        type="file"
        accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp"
        onChange={handleFileChange}
        style={{ display: 'none' }}
        aria-label="Upload environment image"
      />

      {!environment ? (
        <div
          role="button"
          tabIndex={0}
          className={`wf-dropzone ${isDragging ? 'is-dragging' : ''}`}
          onClick={openFilePicker}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              openFilePicker();
            }
          }}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          aria-label="Drag and drop your environment image here, or browse files"
        >
          <div className="wf-dropzone__icon" aria-hidden="true">
            <UploadCloud size={32} />
          </div>
          <h2 className="wf-dropzone__title">Drag and drop your environment image here</h2>
          <p className="wf-dropzone__sub">
            Select a high-clarity snapshot to define the starting state of your world.
          </p>
          <span className="wf-dropzone__browse-btn">Browse Files</span>
          <div>
            <div className="wf-dropzone__specs">
              <span>Supported: PNG, JPG, JPEG, WEBP</span>
              <span>•</span>
              <span>Maximum file size: 10 MB</span>
            </div>
          </div>
        </div>
      ) : (
        <div className="wf-card wf-card-glow wf-preview-card">
          <div className="wf-preview-card__media">
            <img
              src={environment.dataUrl}
              alt={`Uploaded starting environment: ${environment.fileName}`}
              className="wf-preview-card__img"
            />
            <div className="wf-preview-card__badge">
              <span className="wf-badge wf-badge--running">
                <CheckCircle2 size={13} aria-hidden="true" />
                Upload Successful
              </span>
            </div>
          </div>

          <div className="wf-preview-card__meta">
            <div className="wf-preview-card__file">
              <span className="wf-preview-card__name" title={environment.fileName}>
                <ImageIcon
                  size={15}
                  style={{ display: 'inline', verticalAlign: '-2px', marginRight: '6px', color: 'var(--accent-purple)' }}
                  aria-hidden="true"
                />
                {environment.fileName}
              </span>
              <span className="wf-preview-card__size">
                {formatFileSize(environment.fileSize)}
                {environment.width && environment.height ? ` • ${environment.width} × ${environment.height}px` : ''}
              </span>
            </div>

            <div className="wf-preview-card__actions">
              <Button variant="secondary" size="sm" onClick={openFilePicker}>
                <RefreshCw size={14} aria-hidden="true" />
                Replace Image
              </Button>
              <Button
                variant="danger"
                size="sm"
                onClick={() => {
                  setError('');
                  onRemoveEnvironment?.();
                }}
              >
                <Trash2 size={14} aria-hidden="true" />
                Remove Image
              </Button>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="wf-alert wf-alert--error" role="alert">
          <AlertCircle size={18} aria-hidden="true" />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
