#!/bin/sh
# Rebuilds vendor/cpp-eh/: libc++, libc++abi and libunwind for wasm32-wasip1 with C++ exceptions
# switched on. @yowasp/clang ships these libraries built with -fno-exceptions, so code that uses
# try/throw/catch is linked against these instead (see src/workers/cpp-compiler.worker.ts).
#
# The sources are pinned to the LLVM commit @yowasp/clang 22.0.0-git20695 was built from, so the
# libraries match the headers inside its resources. Uses the legacy WebAssembly exception-handling
# instructions, which run in Chrome 95+, Firefox 100+ and Safari 15.2+.
#
# Needs: curl, git, cmake, ninja. Run from packages/code-runner.
set -eu

LLVM_COMMIT=97196c8eeb1d495fa43bb8af2fb26af5ef5b89fb
WASI_SDK_VERSION=29
WORK=${WORK:-$(mktemp -d)}
OUT=$(pwd)/vendor/cpp-eh

cd "$WORK"
WASI_SDK=wasi-sdk-${WASI_SDK_VERSION}.0-x86_64-linux
[ -d "$WASI_SDK" ] || curl -sSL "https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-${WASI_SDK_VERSION}/${WASI_SDK}.tar.gz" | tar xzf -
W=$WORK/$WASI_SDK

if [ ! -d llvm ]; then
  git init -q llvm && cd llvm
  git remote add origin https://github.com/llvm/llvm-project
  git config core.sparseCheckout true
  printf '/libcxx/\n/libcxxabi/\n/libunwind/\n/libc/\n/runtimes/\n/cmake/\n/llvm/cmake/\n/llvm/utils/llvm-lit/\n/third-party/\n' > .git/info/sparse-checkout
  git fetch -q --depth 1 --filter=blob:none origin "$LLVM_COMMIT"
  git checkout -q FETCH_HEAD
  cd ..
fi

cat > toolchain.cmake <<END
set(CMAKE_SYSTEM_NAME WASI)
set(CMAKE_SYSTEM_VERSION 1)
set(CMAKE_SYSTEM_PROCESSOR wasm32)
list(APPEND CMAKE_MODULE_PATH $W/share/cmake)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
set(CMAKE_C_COMPILER $W/bin/clang)
set(CMAKE_C_COMPILER_TARGET wasm32-wasip1)
set(CMAKE_CXX_COMPILER $W/bin/clang++)
set(CMAKE_CXX_COMPILER_TARGET wasm32-wasip1)
set(CMAKE_AR $W/bin/ar)
set(CMAKE_RANLIB $W/bin/ranlib)
set(EHF "--sysroot $W/share/wasi-sysroot -mcpu=lime1 -fwasm-exceptions -mllvm -wasm-use-legacy-eh=true")
set(CMAKE_C_FLAGS "\${EHF}")
set(CMAKE_CXX_FLAGS "\${EHF}")
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
END

# Same options as YoWASP's build (and wasi-sdk), with exceptions and the LLVM unwinder switched on.
cmake -G Ninja -B build -S llvm/runtimes \
  -DCMAKE_BUILD_TYPE=MinSizeRel \
  -DCMAKE_TOOLCHAIN_FILE="$WORK/toolchain.cmake" \
  -DLLVM_ENABLE_RUNTIMES="libcxx;libcxxabi;libunwind" \
  -DLIBCXX_ENABLE_THREADS=ON -DLIBCXX_BUILD_EXTERNAL_THREAD_LIBRARY=ON \
  -DLIBCXX_ENABLE_SHARED=OFF -DLIBCXX_ENABLE_EXCEPTIONS=ON -DLIBCXX_ENABLE_FILESYSTEM=ON \
  -DLIBCXX_ENABLE_EXPERIMENTAL_LIBRARY=OFF -DLIBCXX_ENABLE_ABI_LINKER_SCRIPT=OFF \
  -DLIBCXX_CXX_ABI=libcxxabi -DLIBCXX_HAS_MUSL_LIBC=ON -DLIBCXX_ABI_VERSION=2 \
  -DLIBCXX_INCLUDE_TESTS=OFF -DLIBCXX_INCLUDE_BENCHMARKS=OFF \
  -DLIBCXXABI_ENABLE_THREADS=ON -DLIBCXXABI_BUILD_EXTERNAL_THREAD_LIBRARY=ON \
  -DLIBCXXABI_ENABLE_PIC=OFF -DLIBCXXABI_ENABLE_SHARED=OFF -DLIBCXXABI_ENABLE_EXCEPTIONS=ON \
  -DLIBCXXABI_USE_LLVM_UNWINDER=ON \
  -DLIBUNWIND_ENABLE_SHARED=OFF -DLIBUNWIND_ENABLE_THREADS=OFF -DLIBUNWIND_HIDE_SYMBOLS=ON \
  -DCMAKE_INSTALL_PREFIX="$WORK/prefix"
ninja -C build install

mkdir -p "$OUT"
cp "$WORK/prefix/lib/libc++.a" "$WORK/prefix/lib/libc++abi.a" "$WORK/prefix/lib/libunwind.a" "$OUT/"
ls -la "$OUT"
