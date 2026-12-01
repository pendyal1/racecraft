import {build,context} from 'esbuild';
import {readFile,mkdir,writeFile,rm} from 'node:fs/promises';
const options={entryPoints:['src/main.tsx'],bundle:true,format:'esm',outdir:'dist/assets',entryNames:'app-[hash]',minify:true,metafile:true,target:'es2022',jsx:'automatic',define:{'process.env.NODE_ENV':'"production"'},logLevel:'info'};
await rm('dist',{recursive:true,force:true});await mkdir('dist/assets',{recursive:true});
async function html(result){const outputs=Object.keys(result.metafile.outputs);const js=outputs.find(f=>f.endsWith('.js'));const css=outputs.find(f=>f.endsWith('.css'));const source=await readFile('index.html','utf8');await writeFile('dist/index.html',source.replace('/src/main.tsx','/'+js.slice(5)).replace('</head>',`<link rel="stylesheet" href="/${css.slice(5)}"/></head>`));}
await html(await build(options));
if(process.argv.includes('--watch')){const ctx=await context({...options,plugins:[{name:'html',setup(b){b.onEnd(r=>{if(r.metafile)return html(r);});}}]});await ctx.watch();console.log('Watching frontend sources. Serve the app with uvicorn backend.main:app.');}
