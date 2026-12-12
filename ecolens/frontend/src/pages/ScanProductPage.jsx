import { useEffect, useRef, useState } from 'react';
import { useProduct } from '../contexts/ProductContext';
import { BarcodeFormat, DecodeHintType } from '@zxing/library';
import { BrowserMultiFormatReader } from '@zxing/browser';
import ProductDetails from '../components/ProductDetails';

const PRODUCT_BARCODE_FORMATS = [
  BarcodeFormat.EAN_13,
  BarcodeFormat.EAN_8,
  BarcodeFormat.UPC_A,
  BarcodeFormat.UPC_E,
  BarcodeFormat.CODE_128,
];

const PRODUCT_SCAN_HINTS = new Map([
  [DecodeHintType.POSSIBLE_FORMATS, PRODUCT_BARCODE_FORMATS],
  [DecodeHintType.TRY_HARDER, true],
]);

export default function ScanProductPage({ onNavigate }) {
  const [barcode, setBarcode] = useState('');
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(false);
  const [cameraLoading, setCameraLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraMessage, setCameraMessage] = useState('');
  const [isProcessingScan, setIsProcessingScan] = useState(false);
  const videoRef = useRef(null);
  const scannerRef = useRef(null);
  const noBarcodeTimerRef = useRef(null);
  const lastDecodedRef = useRef('');
  const { setLatestProduct } = useProduct();

  const logCameraStreamState = (stream) => {
    const tracks = stream?.getVideoTracks?.() || [];
    console.log('Camera stream diagnostics:', {
      trackCount: tracks.length,
      tracks: tracks.map((track) => ({
        readyState: track.readyState,
        enabled: track.enabled,
        muted: track.muted,
        settings: track.getSettings ? track.getSettings() : null,
      })),
    });
  };

  const normalizeBarcode = (value) => String(value ?? '').replace(/\s+/g, '').trim();

  const waitForVideoReady = (video) => new Promise((resolve, reject) => {
    if (!video) {
      resolve();
      return;
    }

    if (video.readyState >= 2 && video.videoWidth > 0 && video.videoHeight > 0) {
      console.log('Video already ready:', { videoWidth: video.videoWidth, videoHeight: video.videoHeight });
      resolve();
      return;
    }

    const onReady = () => {
      cleanup();
      if (video.videoWidth > 0 && video.videoHeight > 0) {
        resolve();
      } else {
        reject(new Error('Camera stream has no visible video dimensions.'));
      }
    };

    const onError = () => {
      cleanup();
      reject(new Error('Video stream failed to load.'));
    };

    const cleanup = () => {
      video.removeEventListener('loadedmetadata', onReady);
      video.removeEventListener('canplay', onReady);
      video.removeEventListener('error', onError);
    };

    video.addEventListener('loadedmetadata', onReady, { once: true });
    video.addEventListener('canplay', onReady, { once: true });
    video.addEventListener('error', onError, { once: true });
  });

  const logCameraDebug = () => {
    console.log('Camera debug:', {
      protocol: window.location.protocol,
      hostname: window.location.hostname,
      href: window.location.href,
      isSecureContext: window.isSecureContext,
      mediaDevices: !!navigator.mediaDevices,
      getUserMedia: !!navigator.mediaDevices?.getUserMedia,
    });
  };

  const stopCameraScan = () => {
    if (noBarcodeTimerRef.current) {
      window.clearTimeout(noBarcodeTimerRef.current);
      noBarcodeTimerRef.current = null;
    }

    if (scannerRef.current) {
      try {
        if (typeof scannerRef.current.stop === 'function') {
          scannerRef.current.stop();
        }
        if (typeof scannerRef.current.reset === 'function') {
          scannerRef.current.reset();
        }
      } catch (error) {
        // ignore shutdown errors
      }
      scannerRef.current = null;
    }

    const video = videoRef.current;
    if (video) {
      try {
        video.pause();
      } catch (error) {
        // ignore pause errors
      }

      if (video.srcObject) {
        const stream = video.srcObject;
        if (typeof stream.getTracks === 'function') {
          stream.getTracks().forEach((track) => track.stop());
        }
        video.srcObject = null;
      }
    }

    setCameraActive(false);
    setCameraLoading(false);
  };

  useEffect(() => {
    return () => {
      stopCameraScan();
    };
  }, []);

  const findProduct = async (rawBarcode) => {
    const normalizedValue = normalizeBarcode(rawBarcode);

    if (!normalizedValue) {
      // invalid input: return null to indicate not found / invalid
      setMessage('Please enter a barcode first.');
      return null;
    }

    const apiUrl = `/api/product/${encodeURIComponent(normalizedValue)}`;
    const response = await fetch(apiUrl);

    if (response.status === 404) {
      const payload = await response.json().catch(() => ({}));
      setMessage(payload.message || 'Product not found in the supported databases.');
      setProduct(null);
      return null;
    }

    if (response.status === 503) {
      const payload = await response.json().catch(() => ({}));
      setMessage(payload.message || 'External product database is temporarily unavailable.');
      setProduct(null);
      return null;
    }

    if (!response.ok) {
      throw new Error('Could not load product.');
    }

    const data = await response.json();
    const resolvedProduct = data && data.product ? data.product : data;
    setProduct(resolvedProduct);
    if (typeof setLatestProduct === 'function') setLatestProduct(resolvedProduct);
    setMessage('');
    return resolvedProduct;
  };

  const fetchProductByBarcode = async (barcodeValue) => {
    await findProduct(barcodeValue);
  };

  const searchProduct = async () => {
    const trimmedBarcode = normalizeBarcode(barcode);

    if (!trimmedBarcode) {
      setProduct(null);
      setMessage('Please enter a barcode first.');
      return;
    }

    setLoading(true);
    setMessage('');
    setProduct(null);

    try {
      const result = await findProduct(trimmedBarcode);
      if (result && onNavigate) {
        onNavigate('dashboard');
      }
    } catch (error) {
      setMessage('Could not search the barcode right now.');
    } finally {
      setLoading(false);
    }
  };

  const searchBarcodeFromCamera = async (detectedBarcode) => {
    if (isProcessingScan) {
      return;
    }

    const trimmedBarcode = normalizeBarcode(detectedBarcode);

    if (!/^\d{8,14}$/.test(trimmedBarcode)) {
      setCameraMessage('Invalid barcode detected. Please try another barcode.');
      stopCameraScan();
      return;
    }

    setIsProcessingScan(true);
    setLoading(true);
    setCameraMessage('');
    setMessage('');
    setProduct(null);

    console.log('Lookup function called with decoded barcode:', trimmedBarcode);

    try {
      const result = await findProduct(trimmedBarcode);
      console.log('Lookup completed for decoded barcode:', trimmedBarcode, { found: !!result });
      if (result && onNavigate) {
        onNavigate('dashboard');
      }
    } catch (error) {
      console.error('Lookup failed for decoded barcode:', trimmedBarcode, error);
      setMessage('Could not search the barcode right now.');
    } finally {
      setLoading(false);
      setIsProcessingScan(false);
      stopCameraScan();
    }
  };

  const startCameraScan = async () => {
    if (isProcessingScan) {
      return;
    }

    console.log('Scan button clicked');
    logCameraDebug();

    if (typeof window === 'undefined') {
      setCameraMessage('Camera scanning is not available in this browser or context. Please use manual barcode entry.');
      return;
    }

    const isLocalDevelopment = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const secureContextAllowed = window.isSecureContext || isLocalDevelopment;
    console.log('Camera check:', {
      isSecureContext: window.isSecureContext,
      hostname: window.location.hostname,
      allowed: secureContextAllowed,
      mediaDevices: !!navigator.mediaDevices,
      getUserMedia: !!navigator.mediaDevices?.getUserMedia,
    });

    if (!secureContextAllowed) {
      setCameraMessage('Camera access requires HTTPS or localhost.');
      return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setCameraMessage('Camera access is not supported in this browser. Please use manual barcode entry.');
      return;
    }

    setCameraMessage('');
    setMessage('');
    setProduct(null);
    setCameraLoading(true);
    setCameraActive(false);

    console.log('startCameraScan: preparing to start camera (diagnostics)');

    try {
      if (!videoRef.current) {
        throw new Error('Video element not ready');
      }

      // Diagnostics: ensure no leftover scanner/stream remains
      try {
        console.log('startCameraScan: videoRef exists, scannerRef?', !!scannerRef.current);
        if (scannerRef.current) {
          console.log('startCameraScan: previous scanner detected, attempting shutdown');
          try { if (typeof scannerRef.current.stop === 'function') scannerRef.current.stop(); } catch (e) { console.warn('stop() failed on previous scanner', e); }
          try { if (typeof scannerRef.current.reset === 'function') scannerRef.current.reset(); } catch (e) { console.warn('reset() failed on previous scanner', e); }
          scannerRef.current = null;
        }
      } catch (diagErr) {
        console.warn('startCameraScan: diagnostics failure', diagErr);
      }

      const video = videoRef.current;
      video.autoplay = true;
      video.muted = true;
      video.playsInline = true;
      video.setAttribute('playsinline', 'true');
      video.srcObject = null;

      let stream;
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      } catch (basicError) {
        console.log('Basic camera stream failed; retrying with environment constraints.', basicError);
        stream = await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: { ideal: 'environment' },
            width: { ideal: 1280 },
            height: { ideal: 720 },
          },
          audio: false,
        });
      }

      logCameraStreamState(stream);
      // If a previous stream remained on the video element, stop it before attaching new one
      if (video.srcObject) {
        try {
          const prev = video.srcObject;
          if (typeof prev.getTracks === 'function') {
            prev.getTracks().forEach((t) => { try { t.stop(); } catch (e) { /* ignore */ } });
          }
        } catch (stopErr) {
          console.warn('Failed stopping previous video tracks', stopErr);
        }
        try { video.srcObject = null; } catch (e) { /* ignore */ }
      }
      video.srcObject = stream;

      // Make the preview visible before attempting to play so browsers provide frames
      setCameraActive(true);

      try {
        await video.play();
      } catch (playError) {
        console.error('video.play() failed:', playError);
        throw playError;
      }

      await waitForVideoReady(video);

      console.log('Camera video dimensions ready:', {
        videoWidth: video.videoWidth,
        videoHeight: video.videoHeight,
      });

      if (!video.videoWidth || !video.videoHeight) {
        throw new Error('Camera stream is live but video dimensions are still zero.');
      }

      // Quick diagnostic: ensure we can create a canvas and get a 2D context
      try {
        const testCanvas = document.createElement('canvas');
        testCanvas.width = Math.max(1, video.videoWidth);
        testCanvas.height = Math.max(1, video.videoHeight);
        const testCtx = testCanvas.getContext && testCanvas.getContext('2d');
        if (!testCtx) {
          console.error('Canvas 2D context is not available. Aborting scanner start.', { testCanvas });
          setCameraMessage('Unable to initialize scanner: canvas context unavailable.');
          stopCameraScan();
          return;
        }
      } catch (canvasErr) {
        console.error('Could not create or initialize a canvas for scanning:', canvasErr);
        setCameraMessage('Unable to initialize scanner: canvas creation failed.');
        stopCameraScan();
        return;
      }

      const scanner = new BrowserMultiFormatReader(PRODUCT_SCAN_HINTS, {
        delayBetweenScanAttempts: 100,
        tryHarder: true,
      });
      scannerRef.current = scanner;

      noBarcodeTimerRef.current = window.setTimeout(() => {
        setCameraMessage('No barcode detected. Please try again or use manual barcode entry.');
        stopCameraScan();
      }, 15000);

      console.log('Scanner started successfully.');

      try {
        await scanner.decodeFromStream(stream, video, async (result, error, controls) => {
        if (result) {
          const decodedText = normalizeBarcode(result.getText());
          const format = result.getBarcodeFormat?.()?.toString?.() || 'Unknown';

          if (!/^\d{8,14}$/.test(decodedText)) {
            console.log('Non-product barcode ignored:', { decodedText, format });
            return;
          }

          console.log('Barcode successfully decoded:', {
            text: decodedText,
            format,
          });

          if (noBarcodeTimerRef.current) {
            window.clearTimeout(noBarcodeTimerRef.current);
            noBarcodeTimerRef.current = null;
          }

          if (controls && typeof controls.stop === 'function') {
            controls.stop();
          }

          await searchBarcodeFromCamera(decodedText);
          return;
        }

        if (error && error?.name !== 'NotFoundException' && Date.now() % 2000 < 200) {
          console.log('Decode failure:', {
            name: error?.name,
            message: error?.message,
          });
        }

        // ZXing returns NotFoundException frequently when a frame contains no barcode — ignore per-frame
        if (error?.name === 'NotFoundException') {
          return;
        }

        if (error?.name === 'NotAllowedError') {
          setCameraMessage('Camera permission was denied. Please allow camera access in browser settings.');
          if (controls && typeof controls.stop === 'function') {
            controls.stop();
          }
          stopCameraScan();
          return;
        }
        

        if (error?.name === 'NotReadableError') {
          setCameraMessage('Camera is currently being used by another application.');
          if (controls && typeof controls.stop === 'function') {
            controls.stop();
          }
          stopCameraScan();
          return;
        }

        if (error?.name === 'OverconstrainedError') {
          console.error('Camera startup failed (decode callback):', error, error?.name, error?.message, error?.stack);
          setCameraMessage('Unable to start the camera scanner. Please try again or use manual barcode entry.');
          if (controls && typeof controls.stop === 'function') {
            controls.stop();
          }
          stopCameraScan();
          return;
        }

        if (error?.name === 'SecurityError') {
          setCameraMessage('Camera access requires HTTPS or localhost.');
          if (controls && typeof controls.stop === 'function') {
            controls.stop();
          }
          stopCameraScan();
        }
      });
      } catch (decodeStartupError) {
        console.error('Camera startup failed: scanner.decodeFromStream threw', decodeStartupError, decodeStartupError?.name, decodeStartupError?.message, decodeStartupError?.stack);
        setCameraMessage('Unable to start the camera scanner. Please try again or use manual barcode entry.');
        stopCameraScan();
        throw decodeStartupError;
      }
    } catch (error) {
      console.error('Camera startup failed (outer):', error, error?.name, error?.message, error?.stack);
      const name = error?.name || 'UnknownError';

      if (name === 'NotAllowedError') {
        setCameraMessage('Camera permission was denied. Please allow camera access in browser settings.');
      } else if (name === 'NotFoundError') {
        setCameraMessage('No camera was detected. Please use manual barcode entry.');
      } else if (name === 'NotReadableError') {
        setCameraMessage('Camera is currently being used by another application.');
      } else if (name === 'OverconstrainedError' || name === 'SecurityError') {
        setCameraMessage(name === 'SecurityError'
          ? 'Camera access requires HTTPS or localhost.'
          : 'Unable to start the camera scanner. Please try again or use manual barcode entry.');
      } else {
        setCameraMessage('Unable to start the camera scanner. Please try again or use manual barcode entry.');
      }

      stopCameraScan();
    } finally {
      setCameraLoading(false);
    }
  };

  return (
    <div className="page-container">
      <section className="products-intro card">
        <p className="section-label">📱 Scan Product</p>
        <h1>Look Up Product by Barcode</h1>
        <p className="subtitle">
          Discover environmental information about any product using barcode scanning or manual entry.
        </p>

        <div className="scan-methods">
          <div className="method-card">
            <div className="method-icon">✏️</div>
            <h3>Manual Entry</h3>
            <p>Type the 8-14 digit barcode directly</p>
            <div className="search-bar">
              <input
                type="text"
                value={barcode}
                onChange={(event) => setBarcode(event.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && searchProduct()}
                placeholder="Enter barcode (8-14 digits)"
                aria-label="Barcode input"
                className="barcode-input"
              />
              <button 
                className="btn-primary"
                onClick={searchProduct} 
                disabled={loading}
              >
                {loading ? '⏳ Searching...' : 'Find Product'}
              </button>
            </div>
          </div>

          <div className="method-divider">OR</div>

          <div className="method-card">
            <div className="method-icon">📷</div>
            <h3>Camera Scan</h3>
            <p>Use your device's camera to scan barcodes instantly</p>
            <div className="camera-controls">
              <button 
                className={`btn-primary camera-button ${cameraActive ? 'active' : ''}`}
                onClick={startCameraScan} 
                disabled={cameraLoading || cameraActive || isProcessingScan}
              >
                {cameraLoading ? '⏳ Opening Camera...' : cameraActive ? '🎥 Camera Active' : '📷 Start Camera'}
              </button>
              {cameraActive && (
                <button 
                  className="btn-secondary"
                  onClick={stopCameraScan}
                >
                  ⏹️ Stop Camera
                </button>
              )}
            </div>
          </div>
        </div>

        <div className={`camera-preview ${cameraActive ? 'visible' : ''}`}>
          <video ref={videoRef} className="camera-video" muted playsInline autoPlay />
          {cameraActive && <div className="camera-focus-box"></div>}
          {cameraActive && <p className="camera-hint">Point camera at product barcode</p>}
        </div>

        <div className="camera-instructions card">
          <h4>📸 Camera Scanning Tips</h4>
          <ul>
            <li>Make sure the barcode is clearly visible and well-lit</li>
            <li>Position the barcode in the center of the screen</li>
            <li>Keep the barcode steady for 2-3 seconds</li>
            <li>If not detected within 15 seconds, try manual entry</li>
            <li>Browser will ask for camera permission—please allow it to continue</li>
          </ul>
        </div>
      </section>

      {loading && (
        <div className="card status-card loading-state">
          <div className="spinner"></div>
          <p>🔍 Looking up product...</p>
        </div>
      )}
      
      {cameraMessage && (
        <div className="card status-card error">
          <p><strong>⚠️ Camera Error:</strong> {cameraMessage}</p>
          <p className="error-hint">Try manual barcode entry or refresh the page to retry.</p>
        </div>
      )}
      
      {message && (
        <div className="card status-card error">
            <p><strong>❌ Search Result:</strong> {message}</p>
            <p className="error-hint">Try a different barcode.</p>
        </div>
      )}

      {!loading && !message && product && (
        <div className="products-grid-layout single-result-layout">
          <div className="scan-result-header card">
            <p>✅ Product Found!</p>
          </div>
          <ProductDetails product={product} />
        </div>
      )}

      {!loading && !message && !product && !cameraActive && (
        <div className="empty-scan-state card">
          <p className="empty-icon">📦</p>
          <p>No product scanned yet. Enter a barcode or use camera scanning to get started.</p>
        </div>
      )}
    </div>
  );
}
