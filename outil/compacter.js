// Réduit la page assemblée : node compacter.js boussole.html boussole.compact.html
// Outils nécessaires, une fois : npm install terser@5 clean-css@5
const fs=require('fs'),req=require('module').createRequire(process.cwd()+'/');const {minify}=req('terser'),CSS=req('clean-css');
(async()=>{let h=fs.readFileSync(process.argv[2],'utf8');
 h=h.replace(/<style>([\s\S]*?)<\/style>/,(_,c)=>'<style>'+new CSS({level:{1:{},2:{restructureRules:true}}}).minify(c).styles+'</style>');
 const m=/<script>([\s\S]*?)<\/script>/.exec(h),r=await minify(m[1],{compress:{passes:3,unsafe_arrows:false},mangle:{toplevel:true},format:{ascii_only:false}});
 h=h.slice(0,m.index)+'<script>'+r.code.replace(/<\/script/g,'<\\/script')+'</script>'+h.slice(m.index+m[0].length);
 fs.writeFileSync(process.argv[3],h.replace(/>\s*\n\s*</g,'><'));console.log(Buffer.byteLength(h),'octets');})();
