import * as T from 'three';

// Stylised architectural panorama, built entirely from geometry and shaders.
export function makeIstanbul(scene) {
  const root=new T.Group();scene.add(root);
  const stone=new T.MeshStandardMaterial({color:0x56575a,roughness:.93});
  const roof=new T.MeshStandardMaterial({color:0x353b40,roughness:.7,metalness:.2});
  const brass=new T.MeshStandardMaterial({color:0xb89a64,roughness:.4,metalness:.7});
  const dark=new T.MeshStandardMaterial({color:0x282e38,roughness:.9});
  const lit=new T.MeshBasicMaterial({color:0x967954});
  const box=(g,x,y,z,w,h,d,m=stone)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(x,y+h/2,z);g.add(o);return o;};
  const cyl=(g,x,y,z,r,h,m=stone,rt=r)=>{const o=new T.Mesh(new T.CylinderGeometry(rt,r,h,48),m);o.position.set(x,y+h/2,z);g.add(o);return o;};
  const dome=(g,x,y,z,r)=>{const o=new T.Mesh(new T.SphereGeometry(r,40,20,0,Math.PI*2,0,Math.PI/2),roof);o.position.set(x,y,z);g.add(o);cyl(g,x,y+r,z,.025,.13,brass);};
  const band=(g,y,r)=>{const o=new T.Mesh(new T.TorusGeometry(r,.025,8,64),stone);o.rotation.x=Math.PI/2;o.position.y=y;g.add(o);};
  // Galata: cylindrical masonry, viewing arcade and conical roof.
  const galata=new T.Group();galata.position.set(-3.6,-.22,-10);galata.scale.setScalar(.67);root.add(galata);
  cyl(galata,0,0,0,.43,2.15);cyl(galata,0,2.15,0,.5,.14);cyl(galata,0,2.29,0,.4,.49);
  band(galata,2.2,.51);band(galata,2.77,.47);
  for(let i=0;i<12;i++){const a=i*Math.PI*2/12;const win=box(galata,Math.sin(a)*.405,2.35,Math.cos(a)*.405,.095,.27,.018,dark);win.rotation.y=a;}
  cyl(galata,0,2.78,0,.49,.78,roof,0);cyl(galata,0,3.55,0,.018,.16,brass);
  // Mosque silhouette: central dome, cascading half-domes and slender minarets.
  const mosque=new T.Group();mosque.position.set(3.4,-.24,-12);mosque.scale.setScalar(.78);root.add(mosque);
  box(mosque,0,0,0,2.1,.7,1.4);cyl(mosque,0,.7,0,.68,.22);dome(mosque,0,.92,0,.72);
  for(const x of [-.7,.7]){dome(mosque,x,.68,.26,.43);for(const z of [-.4,.5])dome(mosque,x,.51,z,.28);}
  for(const [x,z] of [[-1.2,-.5],[1.2,-.5],[-1.2,.55],[1.2,.55]]){cyl(mosque,x,0,z,.07,2.2);cyl(mosque,x,2.2,z,.10,.4,roof,0);for(const y of [1.15,1.65])cyl(mosque,x,y,z,.12,.04);}
  for(let i=0;i<9;i++)box(mosque,-.88+i*.22,.22,.711,.07,.17,.01,lit);
  // City terraces. Seeded dimensions keep the scene identical on every load.
  let seed=31;const rnd=()=>{seed=(seed*16807)%2147483647;return(seed-1)/2147483646;};
  const buildings=new T.InstancedMesh(new T.BoxGeometry(1,1,1),stone,130);
  const roofs=new T.InstancedMesh(new T.ConeGeometry(1,1,4),roof,130);
  const windows=new T.InstancedMesh(new T.PlaneGeometry(.035,.055),lit,520);
  const matrix=new T.Matrix4(),q=new T.Quaternion();let wi=0;
  for(let i=0;i<130;i++){
    const x=(rnd()-.5)*26,z=-14-rnd()*7,w=.13+rnd()*.35,h=.2+rnd()*.65,d=.18+rnd()*.3;
    matrix.compose(new T.Vector3(x,h/2-.23,z),q,new T.Vector3(w,h,d));buildings.setMatrixAt(i,matrix);
    matrix.compose(new T.Vector3(x,h-.18,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),Math.PI/4),new T.Vector3(w*.72,.15,d*.72));roofs.setMatrixAt(i,matrix);
    for(let j=0;j<4;j++){matrix.makeTranslation(x+(j%2-.5)*w*.5,.02+Math.floor(j/2)*h*.38,z+d/2+.003);windows.setMatrixAt(wi++,matrix);}
  }
  root.add(buildings,roofs,windows);box(root,0,-.35,-17,30,.24,8,dark);
  // Maiden's Tower, sitting on its own island in the water.
  const maiden=new T.Group();maiden.position.set(-1.9,-.25,-6.5);maiden.scale.setScalar(.58);root.add(maiden);
  box(maiden,0,0,0,1.1,.12,.7);box(maiden,0,.12,0,.64,.45,.44);box(maiden,0,.57,0,.28,.66,.28);
  cyl(maiden,0,1.23,0,.23,.16,roof);cyl(maiden,0,1.39,0,.2,.32,roof,0);cyl(maiden,0,1.7,0,.012,.25,brass);
  for(const x of [-.2,0,.2])box(maiden,x,.27,.23,.07,.15,.01,lit);
  // Sky dome uses a warm horizon and cool dusk zenith, no image panorama.
  const sky=new T.Mesh(new T.SphereGeometry(45,48,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 v;void main(){float h=normalize(v).y;vec3 c=mix(vec3(.25,.23,.25),vec3(.035,.07,.13),smoothstep(-.04,.38,h));float sun=pow(max(dot(normalize(v),normalize(vec3(-.36,.1,-1.))),0.),500.);c+=vec3(.8,.48,.18)*sun;gl_FragColor=vec4(c,1.);}'}));root.add(sky);
  const waterMaterial=new T.ShaderMaterial({uniforms:{time:{value:0}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float time;varying vec3 v;void main(){float a=sin(v.x*14.+v.y*25.+time*.65)*sin(v.y*31.-time*.45);float b=sin(v.x*5.-v.y*12.+time*.3);float glint=pow(max(0.,a*.7+b*.3),10.);float band=exp(-pow((v.x+2.)*.45,2.));vec3 c=mix(vec3(.045,.09,.13),vec3(.15,.21,.25),a*.2+.45);c+=vec3(.32,.23,.14)*glint*(.12+band*.5);gl_FragColor=vec4(c,1.);}'});
  const water=new T.Mesh(new T.PlaneGeometry(90,90,1,1),waterMaterial);water.rotation.x=-Math.PI/2;water.position.set(0,-.26,-25);root.add(water);
  const terrace=new T.Mesh(new T.BoxGeometry(7,.12,3.2),new T.MeshStandardMaterial({color:0x161c25,roughness:.52,metalness:.15}));terrace.position.set(0,-.19,.6);terrace.receiveShadow=true;root.add(terrace);
  return {root,update:t=>{waterMaterial.uniforms.time.value=t;}};
}

