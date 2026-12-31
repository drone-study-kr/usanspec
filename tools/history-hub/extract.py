from lib import page
import json,base64,sys
ids=['dolmen','comb_pottery','bipa_dagger','gwanggaeto_stele','bulguksa_pagodas','geobukseon','jikji','hunminjeongeum','tripitaka_block']
JS="""()=>{const m=window.viewer.m;const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
const root=m.w;root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert();const out=[],tex={};
const T=t=>{if(!t||!t.image)return null;const im=t.image,k=t.uuid;if(!tex[k]){let c=im;if(!c.toDataURL){c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');if(im.data){const d=x.createImageData(im.width,im.height);d.data.set(im.data);x.putImageData(d,0,0)}else x.drawImage(im,0,0)}tex[k]={w:c.width,h:c.height,png:c.toDataURL('image/png'),flipY:t.flipY,rep:[t.repeat.x,t.repeat.y],off:[t.offset.x,t.offset.y],wrap:t.wrapS}}return k};
root.traverse(o=>{if(!o.isMesh)return;const g=o.geometry.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld));g.computeBoundingBox();const M=o.material;const a=g.attributes;const n=o.isInstancedMesh?o.count:0;
const e={inst:n,name:o.name,par:o.parent===root?'root':(o.parent.name||'grp'),n:a.position.count,bb:[...g.boundingBox.min.toArray(),...g.boundingBox.max.toArray()].map(v=>+v.toFixed(3)),pos:b64(new Float32Array(a.position.array)),nor:b64(new Float32Array(a.normal.array)),uv:a.uv?b64(new Float32Array(a.uv.array)):null,idx:g.index?b64(new Uint32Array(g.index.array)):null,vc:a.color?b64(new Float32Array(a.color.array)):null,groups:g.groups.length,
mat:Array.isArray(M)?'multi':{color:M.color.getHexString(),rough:M.roughness,metal:M.metalness,map:T(M.map),bump:T(M.bumpMap),bs:M.bumpScale,rm:T(M.roughnessMap),nm:T(M.normalMap),side:M.side,tr:M.transparent,op:M.opacity,em:M.emissive.getHexString(),at:M.alphaTest}};out.push(e)});return JSON.stringify({H:m.H,R:m.R,yaw:m.yaw,meshes:out,tex})}"""
with page(300,340,dpr=1) as p:
  for d in ids:
    p.goto(f'http://127.0.0.1:8099/assets/relics/index.html?clean=1&pins=0&title=0&spin=0&id={d}');p.wait_for_timeout(3000)
    s=p.evaluate(JS);open(f'relic_raw/{d}.json','w').write(s);j=json.loads(s)
    print(d,'H',round(j['H'],2),'yaw',j['yaw'],len(s)//1024,'KB')
    for i,m in enumerate(j['meshes']):
      M=m['mat'];print('  ',i,m['inst'],m['n'],m['bb'],M['color'],M['rough'],M['metal'],M['map'] and M['map'][:4],M['bump'] and M['bump'][:4],M['rm'] and M['rm'][:4],M['side'],M['em'])
