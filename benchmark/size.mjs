import fs from 'node:fs';
import zlib from 'node:zlib';
const content=fs.readFileSync(new URL('../webgl/index.html',import.meta.url));
const measurements={raw:content.length,gzip9:zlib.gzipSync(content,{level:9}).length,brotli11:zlib.brotliCompressSync(content,{params:{[zlib.constants.BROTLI_PARAM_QUALITY]:11}}).length};
console.table(Object.entries(measurements).map(([method,bytes])=>({method,bytes,KiB:(bytes/1024).toFixed(2)})));
