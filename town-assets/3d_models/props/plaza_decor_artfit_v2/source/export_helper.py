def export(s,path):
 data=s.export(file_type='glb',include_normals=True);magic,ver,_=struct.unpack_from('<4sII',data);l,typ=struct.unpack_from('<II',data,12);j=json.loads(data[20:20+l]);rest=data[20+l:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':10497,'wrapT':10497},{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
 for t in j.get('textures',[]):t['sampler']=0
 for m in j.get('materials',[]):
  if m.get('alphaMode')=='BLEND':j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['sampler']=1
  if m.get('name')=='crystal':m['emissiveFactor']=[.04,.22,.32]
 buf=json.dumps(j,separators=(',',':')).encode();buf+=b' '*((-len(buf))%4);path.write_bytes(struct.pack('<4sII',magic,ver,20+len(buf)+len(rest))+struct.pack('<II',len(buf),typ)+buf+rest)
