import { useEffect, useRef, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  FileImage,
  Image as ImageIcon,
  Loader2,
  RefreshCw,
  Trash2,
  UploadCloud,
  X,
} from 'lucide-react';
import Button from './Button';
import { formatFileSize } from '../utils/storage';

const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/webp'];
const ALLOWED_EXTENSIONS = /\.(png|jpe?g|webp)$/i;
const MAX_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB

function getFormatLabel(fileType, fileName) {
  if (fileType === 'image/png' || /\.png$/i.test(fileName || '')) return 'PNG';
  if (fileType === 'image/webp' || /\.webp$/i.test(fileName || '')) return 'WEBP';
  if (fileType === 'image/jpeg' || /\.jpe?g$/i.test(fileName || '')) return 'JPG';
  return 'IMAGE';
}

/**
 * Reusable drag-and-drop and file-picker image uploader with format/size validation,
 * drag-over visual states, smooth transitions, and responsive preview card.
 */
export default function ImageUploader({ environment, onSelectEnvironment, onRemoveEnvironment }) {
  const fileInputRef = useRef(null);
  const dragCounterRef = useRef(0);
  const activeRequestIdRef = useRef(0);

  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    return () => {
      // Invalidate any pending async FileReader/Image decode callbacks on unmount
      activeRequestIdRef.current += 1;
    };
  }, []);

  const validateFile = (file) => {
    if (!file) {
      return 'No image file detected. Please drop or select a PNG, JPG, JPEG, or WEBP file.';
    }

    const hasMime = Boolean(file.type);
    const isAllowedMime = hasMime ? ALLOWED_TYPES.includes(file.type.toLowerCase()) : false;
    const isAllowedExt = ALLOWED_EXTENSIONS.test(file.name);

    if ((hasMime && !isAllowedMime) || (!hasMime && !isAllowedExt)) {
      return `Unsupported file format ("${file.name}"). Please upload a PNG, JPG, JPEG, or WEBP image.`;
    }

    if (file.size === 0) {
      return `The file "${file.name}" is empty (0 B). Please select a valid image.`;
    }

    if (file.size > MAX_SIZE_BYTES) {
      return `"${file.name}" is ${formatFileSize(file.size)}, which exceeds the 10 MB maximum file size limit.`;
    }

    return '';
  };

  const processFile = (file) => {
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    setError('');
    setIsProcessing(true);
    const requestId = ++activeRequestIdRef.current;

    const reader = new FileReader();
    reader.onload = () => {
      if (requestId !== activeRequestIdRef.current) return;

      const dataUrl = typeof reader.result === 'string' ? reader.result : '';
      if (!dataUrl) {
        setIsProcessing(false);
        setError('Could not read the selected image file.');
        return;
      }

      const img = new Image();
      img.onload = () => {
        if (requestId !== activeRequestIdRef.current) return;
        setIsProcessing(false);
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
        if (requestId !== activeRequestIdRef.current) return;
        setIsProcessing(false);
        setError(`"${file.name}" appears corrupted or could not be decoded as an image.`);
      };
      img.src = dataUrl;
    };

    reader.onerror = () => {
      if (requestId !== activeRequestIdRef.current) return;
      setIsProcessing(false);
      setError('Failed to read file from disk. Please try again.');
    };

    reader.readAsDataURL(file);
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    if (file) {
      processFile(file);
    }
    // Reset value so re-selecting the exact same file still fires onChange
    event.target.value = '';
  };

  const handleDragEnter = (event) => {
    event.preventDefault();
    event.stopPropagation();
    dragCounterRef.current += 1;
    if (!isDragging) setIsDragging(true);
  };

  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (event.dataTransfer) {
      event.dataTransfer.dropEffect = 'copy';
    }
    if (!isDragging) setIsDragging(true);
  };

  const handleDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    dragCounterRef.current -= 1;
    if (dragCounterRef.current <= 0) {
      dragCounterRef.current = 0;
      setIsDragging(false);
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    dragCounterRef.current = 0;
    setIsDragging(false);

    const files = event.dataTransfer?.files;
    if (!files || files.length === 0) {
      setError('No image file detected in drop. Please drop a PNG, JPG, JPEG, or WEBP file.');
      return;
    }

    processFile(files[0]);
  };

  const openFilePicker = () => {
    if (isProcessing) return;
    fileInputRef.current?.click();
  };

  const handleRemove = () => {
    activeRequestIdRef.current += 1;
    setIsProcessing(false);
    setError('');
    onRemoveEnvironment?.();
  };

  const formatLabel = environment ? getFormatLabel(environment.fileType, environment.fileName) : '';

  return (
    <div className="wf-uploader-root">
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
          className={`wf-dropzone ${isDragging ? 'is-dragging' : ''} ${isProcessing ? 'is-processing' : ''}`}
          onClick={openFilePicker}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              openFilePicker();
            }
          }}
          onDragEnter={handleDragEnter}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          aria-label="Drag and drop your environment image here, or press Enter to browse files"
          aria-busy={isProcessing}
        >
          <div className="wf-dropzone__icon" aria-hidden="true">
            {isProcessing ? (
              <Loader2 size={32} className="wf-spin" />
            ) : (
              <UploadCloud size={32} />
            )}
          </div>

          <h2 className="wf-dropzone__title">
            {isProcessing
              ? 'Processing your environment image...'
              : isDragging
                ? 'Release to upload environment image'
                : 'Drag and drop your environment image here'}
          </h2>

          <p className="wf-dropzone__sub">
            {isDragging
              ? 'Drop your PNG, JPG, JPEG, or WEBP file to generate an instant preview.'
              : 'Select a high-clarity snapshot to define the starting state of your world.'}
          </p>

          <button
            type="button"
            className="wf-dropzone__browse-btn"
            disabled={isProcessing}
            onClick={(e) => {
              e.stopPropagation();
              openFilePicker();
            }}
          >
            <FileImage size={15} aria-hidden="true" />
            Browse Files
          </button>

          <div className="wf-dropzone__specs-wrap">
            <div className="wf-dropzone__specs">
              <span>Supported: PNG, JPG, JPEG, WEBP</span>
              <span aria-hidden="true">•</span>
              <span>Maximum file size: 10 MB</span>
            </div>
          </div>
        </div>
      ) : (
        <div
          className={`wf-card wf-card-glow wf-preview-card ${isDragging ? 'is-dragging' : ''}`}
          onDragEnter={handleDragEnter}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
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

            <div className="wf-preview-card__format-badge">
              <span className="wf-badge wf-badge--blue">
                {formatLabel}
                {environment.width && environment.height
                  ? ` • ${environment.width} × ${environment.height}`
                  : ''}
              </span>
            </div>

            {(isDragging || isProcessing) && (
              <div className="wf-preview-card__drop-overlay" aria-live="polite">
                <div className="wf-preview-card__drop-pill">
                  {isProcessing ? (
                    <>
                      <Loader2 size={18} className="wf-spin" aria-hidden="true" />
                      <span>Replacing environment image...</span>
                    </>
                  ) : (
                    <>
                      <UploadCloud size={18} aria-hidden="true" />
                      <span>Drop image here to replace</span>
                    </>
                  )}
                </div>
              </div>
            )}
          </div>

          <div className="wf-preview-card__meta">
            <div className="wf-preview-card__file">
              <span className="wf-preview-card__name" title={environment.fileName}>
                <ImageIcon
                  size={15}
                  style={{
                    display: 'inline',
                    verticalAlign: '-2px',
                    marginRight: '6px',
                    color: 'var(--accent-purple)',
                  }}
                  aria-hidden="true"
                />
                {environment.fileName}
              </span>
              <span className="wf-preview-card__size">
                {formatFileSize(environment.fileSize)}
                {environment.width && environment.height
                  ? ` • ${environment.width} × ${environment.height}px`
                  : ''}
              </span>
            </div>

            <div className="wf-preview-card__actions">
              <Button
                variant="secondary"
                size="sm"
                onClick={openFilePicker}
                disabled={isProcessing}
                aria-label="Replace uploaded image"
              >
                <RefreshCw size={14} aria-hidden="true" />
                Replace Image
              </Button>
              <Button
                variant="danger"
                size="sm"
                onClick={handleRemove}
                disabled={isProcessing}
                aria-label="Remove uploaded image"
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
          <AlertCircle size={18} style={{ flexShrink: 0 }} aria-hidden="true" />
          <span style={{ flex: 1 }}>{error}</span>
          <button
            type="button"
            className="wf-alert__close"
            onClick={() => setError('')}
            aria-label="Dismiss validation error"
          >
            <X size={15} />
          </button>
        </div>
      )}
    </div>
  );
}
