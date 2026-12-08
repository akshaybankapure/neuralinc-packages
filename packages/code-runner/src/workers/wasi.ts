/**
 * Just enough WASI preview1 to run a single-threaded command module: stdin from a string,
 * stdout/stderr captured, clocks, random, args/env empty, no filesystem.
 */
export class ProcExit {
  constructor(public code: number) {}
}

const ERRNO_SUCCESS = 0;
const ERRNO_BADF = 8;
const ERRNO_NOSYS = 52;

export interface WasiRun {
  exitCode: number;
  stdout: string;
  stderr: string;
}

export function makeWasi(stdin: string, outputLimit = 1 << 20) {
  let memory: WebAssembly.Memory;
  const inBytes = new TextEncoder().encode(stdin);
  let inPos = 0;
  const out: Uint8Array[] = [];
  const err: Uint8Array[] = [];
  let outLen = 0;
  let errLen = 0;
  const view = () => new DataView(memory.buffer);
  const u8 = () => new Uint8Array(memory.buffer);

  const imports = {
    args_get: () => ERRNO_SUCCESS,
    args_sizes_get: (argc: number, bufSize: number) => {
      view().setUint32(argc, 0, true);
      view().setUint32(bufSize, 0, true);
      return ERRNO_SUCCESS;
    },
    environ_get: () => ERRNO_SUCCESS,
    environ_sizes_get: (count: number, size: number) => {
      view().setUint32(count, 0, true);
      view().setUint32(size, 0, true);
      return ERRNO_SUCCESS;
    },
    clock_res_get: (_id: number, res: number) => {
      view().setBigUint64(res, 1000n, true);
      return ERRNO_SUCCESS;
    },
    clock_time_get: (id: number, _precision: bigint, time: number) => {
      const ns = id === 0 ? BigInt(Date.now()) * 1_000_000n : BigInt(Math.round(performance.now() * 1e6));
      view().setBigUint64(time, ns, true);
      return ERRNO_SUCCESS;
    },
    fd_write: (fd: number, iovs: number, iovsLen: number, nwritten: number) => {
      if (fd !== 1 && fd !== 2) return ERRNO_BADF;
      const dv = view();
      let total = 0;
      for (let i = 0; i < iovsLen; i++) {
        const ptr = dv.getUint32(iovs + i * 8, true);
        const len = dv.getUint32(iovs + i * 8 + 4, true);
        total += len;
        if (fd === 1 && outLen < outputLimit) {
          out.push(u8().slice(ptr, ptr + len));
          outLen += len;
        } else if (fd === 2 && errLen < outputLimit) {
          err.push(u8().slice(ptr, ptr + len));
          errLen += len;
        }
      }
      dv.setUint32(nwritten, total, true);
      return ERRNO_SUCCESS;
    },
    fd_read: (fd: number, iovs: number, iovsLen: number, nread: number) => {
      if (fd !== 0) return ERRNO_BADF;
      const dv = view();
      let total = 0;
      for (let i = 0; i < iovsLen && inPos < inBytes.length; i++) {
        const ptr = dv.getUint32(iovs + i * 8, true);
        const len = dv.getUint32(iovs + i * 8 + 4, true);
        const n = Math.min(len, inBytes.length - inPos);
        u8().set(inBytes.subarray(inPos, inPos + n), ptr);
        inPos += n;
        total += n;
      }
      dv.setUint32(nread, total, true);
      return ERRNO_SUCCESS;
    },
    fd_fdstat_get: (fd: number, stat: number) => {
      if (fd > 2) return ERRNO_BADF;
      const dv = view();
      dv.setUint8(stat, 2); // character device
      dv.setUint16(stat + 2, 0, true);
      dv.setBigUint64(stat + 8, 0xffffffffn, true);
      dv.setBigUint64(stat + 16, 0n, true);
      return ERRNO_SUCCESS;
    },
    fd_fdstat_set_flags: () => ERRNO_SUCCESS,
    fd_close: () => ERRNO_SUCCESS,
    fd_seek: () => ERRNO_NOSYS,
    fd_sync: () => ERRNO_SUCCESS,
    fd_prestat_get: () => ERRNO_BADF,
    fd_prestat_dir_name: () => ERRNO_BADF,
    path_open: () => ERRNO_NOSYS,
    poll_oneoff: () => ERRNO_NOSYS,
    sched_yield: () => ERRNO_SUCCESS,
    random_get: (buf: number, len: number) => {
      const b = u8().subarray(buf, buf + len);
      for (let o = 0; o < len; o += 65536) crypto.getRandomValues(b.subarray(o, Math.min(len, o + 65536)));
      return ERRNO_SUCCESS;
    },
    proc_exit: (code: number) => {
      throw new ProcExit(code);
    },
  };

  const proxy = new Proxy(imports as Record<string, (...a: never[]) => number>, {
    get: (t, k: string) => t[k] ?? (() => ERRNO_NOSYS),
  });

  const decode = (chunks: Uint8Array[]) => {
    const all = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
    let o = 0;
    for (const c of chunks) {
      all.set(c, o);
      o += c.length;
    }
    return new TextDecoder().decode(all);
  };

  return {
    imports: { wasi_snapshot_preview1: proxy },
    bindMemory(m: WebAssembly.Memory) {
      memory = m;
    },
    stdout: () => decode(out),
    stderr: () => decode(err),
  };
}
