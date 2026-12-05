const fs=require('fs');
let acorn;
try{acorn=require('acorn')}catch{acorn=require('internal/deps/acorn/acorn/dist/acorn')}
let src=fs.readFileSync(process.argv[2],'utf8');
const tokens=[...acorn.tokenizer(src,{ecmaVersion:'latest'})];
console.log(JSON.stringify(tokens.filter(x=>x.type.label==='string').map(x=>({start:x.start,end:x.end,value:x.value}))));
