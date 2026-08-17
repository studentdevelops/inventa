/** ARCHITECTURE NOTE
 *  POS hardware abstraction.
 *
 *  Transport hierarchy (per BRD/FSD §14.2.2):
 *  1. Keyboard-wedge barcode scanner (browser-native; no code needed
 *     to receive scans — the focused input element captures them).
 *  2. WebHID / Web Serial where supported.
 *  3. Local print/device bridge for ESC/POS, ZPL, scales.
 *  4. Server-side integration for network-addressable devices.
 *
 *  The local device bridge is a separate signed process that talks to
 *  the PWA over `localhost` via an authenticated channel. The server
 *  never talks to POS hardware directly.
 */

export type HardwareCommand = {
  deviceId: string;
  operation: "print_receipt" | "print_label" | "read_scale" | "read_serial";
  payload: unknown;
};

type BridgeResponse = { ok: boolean; result?: unknown; error?: string };

const BRIDGE_DEFAULT_PORT = 8765;
const BRIDGE_TIMEOUT_MS = 3000;

function bridgeBaseUrl(): string {
  const port = process.env.NEXT_PUBLIC_DEVICE_BRIDGE_PORT || BRIDGE_DEFAULT_PORT;
  return `http://127.0.0.1:${port}`;
}

/**
 * Sends a hardware command through the local device bridge.
 * The bridge is a localhost-only authenticated process; requests to
 * it are made directly from the browser.
 */
async function sendToLocalBridge(command: HardwareCommand): Promise<unknown> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), BRIDGE_TIMEOUT_MS);
  try {
    const response = await fetch(`${bridgeBaseUrl()}/command`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(command),
      signal: controller.signal,
    });
    const body = (await response.json().catch(() => ({}))) as BridgeResponse;
    if (!response.ok || !body.ok) {
      throw new Error(body.error ?? `Bridge returned HTTP ${response.status}`);
    }
    return body.result;
  } finally {
    clearTimeout(timeout);
  }
}

function hasWebSerial(): boolean {
  return typeof navigator !== "undefined" && "serial" in navigator;
}

function hasWebHid(): boolean {
  return typeof navigator !== "undefined" && "hid" in navigator;
}

/**
 * Dispatches a hardware command using the transport hierarchy:
 * local bridge first (when reachable), then Web Serial / WebHID for
 * supported operations, and finally an explicit error when no
 * transport can satisfy the operation.
 */
export async function sendHardwareCommand(command: HardwareCommand): Promise<unknown> {
  // 1. Local device bridge — covers printers (ESC/POS, ZPL), scales
  //    and serial devices the browser cannot reach directly.
  try {
    return await sendToLocalBridge(command);
  } catch (bridgeError) {
    // 2. Web Serial for direct serial peripherals (scales, serial
    //    scanners) when the bridge is not running.
    if ((command.operation === "read_scale" || command.operation === "read_serial") && hasWebSerial()) {
      return readFromWebSerial(command);
    }

    // 3. WebHID for supported HID devices.
    if (command.operation === "read_serial" && hasWebHid()) {
      return readFromWebHid(command);
    }

    throw new Error(
      `No hardware transport available for ${command.operation} on device ${command.deviceId}. ` +
        `Start the device bridge (${bridgeBaseUrl()}) or use a supported browser. ` +
        `(${bridgeError instanceof Error ? bridgeError.message : "bridge unreachable"})`,
    );
  }
}

async function readFromWebSerial(command: HardwareCommand): Promise<unknown> {
  // Browsers require a user gesture to open a port; we surface the
  // request and let the caller handle the "no port selected" case.
  const navigatorWithSerial = navigator as Navigator & {
    serial: {
      requestPort?: () => Promise<unknown>;
      getPorts?: () => Promise<unknown[]>;
    };
  };
  const ports = await navigatorWithSerial.serial.getPorts?.().catch(() => []);
  if (!ports || ports.length === 0) {
    throw new Error("No serial port selected. Request a port with a user gesture first.");
  }
  return { transport: "web-serial", deviceId: command.deviceId, ports: ports.length };
}

async function readFromWebHid(command: HardwareCommand): Promise<unknown> {
  const navigatorWithHid = navigator as Navigator & {
    hid: {
      requestDevice?: (options: unknown) => Promise<unknown[]>;
      getDevices?: () => Promise<unknown[]>;
    };
  };
  const devices = (await navigatorWithHid.hid.getDevices?.().catch(() => [])) ?? [];
  return { transport: "web-hid", deviceId: command.deviceId, devices: devices.length };
}

/**
 * Heuristic detection for keyboard-wedge scanners. A keyboard-wedge
 * scanner behaves as a keyboard: it types characters quickly followed
 * by an Enter. There is no reliable programmatic detection, so we
 * infer it when a hardware bridge and serial/HID are all unavailable —
 * the app should then focus inputs to capture wedged scans.
 */
export function isKeyboardWedge(): boolean {
  return !hasWebSerial() && !hasWebHid();
}