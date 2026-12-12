const v=require('gltf-validator'),fs=require('fs');
(async()=>{
for (const path of process.argv.slice(2)){
 const info=await v.validateBytes(new Uint8Array(fs.readFileSync(path)),{uri:path,maxIssues:1000})
 const {numErrors,numWarnings,messages}=info.issues;
 console.log(path,numErrors,numWarnings,[...new Set(messages.map(x=>x.code))]);
 fs.writeFileSync(path+'.json',JSON.stringify(info,null,2));
 if(numErrors)process.exitCode=1;
}
})()
