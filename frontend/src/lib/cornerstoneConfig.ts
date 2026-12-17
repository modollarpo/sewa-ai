import dicomParser from 'dicom-parser';
import { init as csInit } from '@cornerstonejs/core';
import { init as csToolsInit, addTool } from '@cornerstonejs/tools';
import wadoImageLoader from '@cornerstonejs/dicom-image-loader';
import { WindowLevelTool, PanTool, ZoomTool, LengthTool, RectangleROITool } from '@cornerstonejs/tools';

let initialized = false;
let initPromise: Promise<void> | null = null;

export async function initCornerstone(): Promise<void> {
  if (initialized) return;
  if (initPromise) return initPromise;

  initPromise = (async () => {
    const loader = wadoImageLoader as any;
    if (loader?.external) {
      loader.external.dicomParser = dicomParser;
    }
    if (typeof loader?.init === 'function') {
      loader.init({ maxWebWorkers: Math.min(navigator.hardwareConcurrency || 1, 4) });
    } else if (typeof loader?.configure === 'function') {
      loader.configure({
        useWebWorkers: true,
        maxWebWorkers: Math.min(navigator.hardwareConcurrency || 1, 4),
        decodeConfig: { convertFloatPixelDataToInt: false },
      });
    }

    await csInit({
      gpuTier: { tier: 2 },
      isMobile: false,
      rendering: { preferSizeOverAccuracy: false, useCPURendering: true, strictZSpacingForVolumeViewport: false },
    });

    await csToolsInit();

    addTool(WindowLevelTool);
    addTool(PanTool);
    addTool(ZoomTool);
    addTool(LengthTool);
    addTool(RectangleROITool);

    initialized = true;
  })();

  try {
    await initPromise;
  } catch (err) {
    initPromise = null;
    throw err;
  }
}
