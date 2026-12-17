import { getModule } from "./data.js";
import { parseGstin, stateIdFromCode } from "./gstin.js";
import type { StateInfo } from "./types.js";

function states(): StateInfo[] {
  return getModule<{ states: StateInfo[] }>("states").states;
}

/** All states/UTs (plus OT 97 and foreign 96). */
export function listStates(): StateInfo[] {
  return states();
}

/** Look up a state by id (`state.MH`), ISO suffix (`MH`) or GST code (`27` / `"27"`). */
export function getState(key: string | number): StateInfo | undefined {
  const k = String(key).trim();
  if (/^\d{1,2}$/.test(k)) {
    const id = stateIdFromCode(k);
    return states().find((s) => s.id === id);
  }
  const id = k.startsWith("state.") ? k : `state.${k.toUpperCase()}`;
  return states().find((s) => s.id === id);
}

/** State of a GSTIN (from its first two digits). */
export function stateFromGstin(gstin: string): StateInfo | undefined {
  const info = parseGstin(gstin);
  return info.state_id ? getState(info.state_id) : undefined;
}

interface PinTable {
  two_digit: Record<string, string>;
  three_digit_exceptions: Record<string, string>;
}

/** Best-effort state from a 6-digit PIN code (postal circle). GSTIN beats PIN when both exist. */
export function stateFromPin(pin: string): StateInfo | undefined {
  const p = pin.replace(/\D/g, "");
  if (p.length !== 6) return undefined;
  const engine = getModule<{ detection: { pin_to_state: PinTable } }>("combination_engine");
  const t = engine.detection.pin_to_state;
  const exc = t.three_digit_exceptions[p.slice(0, 3)];
  const id = (exc ?? t.two_digit[p.slice(0, 2)])?.split(" ")[0];
  return id ? getState(id) : undefined;
}

/** True if this GST state code uses UTGST instead of SGST. */
export function usesUtgst(key: string | number): boolean {
  return getState(key)?.gst_tax_type === "UTGST";
}
