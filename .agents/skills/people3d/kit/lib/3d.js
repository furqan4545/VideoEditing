// The 3D style: a small lit world, a camera that never rests, and ready-made people, places and things.
// Everything on screen is worked out from the time of the scene alone, so any frame can be asked for in any order.
// How a frame is made: the world is drawn many times with the camera, the lights and the moment moved a hair each
// time, and the average is kept. That gives real soft shadows, light that gathers in corners, a lens that blurs what
// is out of focus, and motion blur, all from one simple trick.
;(function () {
  const T = window.THREE
  const Kit = (window.Kit = window.Kit || {})
  const W = 1080
  const H = 1920
  const DEG = Math.PI / 180
  /** Where the point the camera looks at lands on the screen: the middle of the part above the captions. */
  const EYE_Y = 700
  const FPS = 30
  const { max, min, sin, cos, sqrt, abs, PI, floor, ceil, atan2, exp, log, hypot } = Math
  const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x)
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (a, b, x) => {
    const t = clamp((x - a) / (b - a || 1e-6))
    return t * t * (3 - 2 * t)
  }
  const vec = a => (a && a.isVector3 ? a.clone() : a && a.isObject3D ? a.getWorldPosition(new T.Vector3()) : new T.Vector3(a?.[0] ?? 0, a?.length === 2 ? 0 : (a?.[1] ?? 0), a?.length === 2 ? a[1] : (a?.[2] ?? 0)))
  const ease = e => (typeof e === 'function' ? e : (window.gsap && window.gsap.parseEase(e || 'power2.inOut')) || (x => x * x * (3 - 2 * x)))

  // ---------------------------------------------------------------- colours
  const NAMED = {
    white: '#f1eee8', black: '#15161a', grey: '#7c7f86', steel: '#b9bec6', iron: '#3a3d44', wood: '#9a6a43', darkwood: '#5a3b28',
    skin1: '#f0c9a8', skin2: '#d79f74', skin3: '#a8704a', skin4: '#6e452f', red: '#c8473c', green: '#4d8a5c', blue: '#3f6fa8', yellow: '#e6b34a',
    brick: '#8a4a3b', asphalt: '#2b2e35', concrete: '#6d7077', grass: '#4c6b3c', leaf: '#4f7d4a', paper: '#efe8da', cream: '#e9dcc3', denim: '#33435f', pink: '#d98a94',
  }
  const pal = { ground: '#141a26', ink: '#f3efe7', accent: '#ffb35c', second: '#5f7f9a' }
  let palRead = false
  function readPalette() {
    if (palRead || !document.documentElement) return
    palRead = true
    const css = getComputedStyle(document.documentElement)
    for (const k of Object.keys(pal)) {
      const v = css.getPropertyValue(`--${k}`).trim()
      if (/^#[0-9a-f]{6}$/i.test(v)) pal[k] = v
    }
  }
  /** A colour by name (ground, ink, accent, second, steel, wood, skin2...) or as #rrggbb. */
  function col(c, fallback = '#8a8d94') {
    if (c && c.isColor) return c.clone()
    readPalette()
    const v = pal[c] ?? NAMED[c] ?? (typeof c === 'string' && /^#|^rgb|^hsl/.test(c) ? c : fallback)
    return new T.Color(v)
  }
  const mix = (a, b, t) => col(a).lerp(col(b), t)
  /** The same colour, lighter or darker (amount -1 to 1), as #rrggbb. */
  Kit.shade = (c, amount = 0, saturation = 0) => {
    const x = col(c)
    const k = x.getHSL({})
    return `#${x.setHSL(k.h, clamp(k.s * (1 + saturation)), clamp(k.l + amount * (amount > 0 ? 1 - k.l : k.l))).getHexString()}`
  }
  Kit.mix = (a, b, t = 0.5) => `#${mix(a, b, t).getHexString()}`

  // ---------------------------------------------------------------- how surfaces feel: roughness, metal, glow, grain
  // Real surfaces, scanned (Poly Haven, CC0; see surfaces/manifest.json). Only their relief and their light and dark are used.
  const SURFACE = { jersey: 1, denim: 2, linen: 3, oak: 4, leather: 5, concrete: 6, rock: 7, asphalt: 8 }
  // The fifth number says which real surface lies on it.
  const FEEL = {
    matte: [0.82, 0, 0, 0.25], clay: [0.74, 0, 0, 0.35], fabric: [0.95, 0, 0, 0.75, 1], denim: [0.9, 0, 0, 0.7, 2], linen: [0.95, 0, 0, 0.75, 3], stone: [0.9, 0, 0, 0.8, 7], skin: [0.56, 0, 0, 0.04], plastic: [0.42, 0, 0, 0.03], gloss: [0.14, 0, 0, 0],
    paint: [0.26, 0.12, 0, 0.0], metal: [0.34, 1, 0, 0.08], chrome: [0.12, 1, 0, 0], rubber: [0.8, 0, 0, 0.12], wood: [0.58, 0, 0, 0.45, 4], concrete: [0.94, 0, 0, 0.9, 6],
    ceramic: [0.24, 0, 0, 0], leather: [0.5, 0, 0, 0.5, 5], paper: [0.9, 0, 0, 0.15], leaf: [0.66, 0, 0, 0.5], hair: [0.5, 0, 0, 0.55], glow: [1, 0, 1, 0], wet: [0.18, 0, 0, 0.3],
  }
  const feel = m => (Array.isArray(m) ? m : FEEL[m] || FEEL.matte)

  // ---------------------------------------------------------------- shared numbers for every shader
  const U = {
    uHor: { value: new T.Color() }, uZen: { value: new T.Color() }, uSunDir: { value: new T.Vector3(0, 0.2, -1) }, uSunCol: { value: new T.Color() },
    uFog: { value: new T.Vector4(0.03, 0.25, 0, 0) }, uTime: { value: 0 }, uStars: { value: 0 }, uJit: { value: new T.Vector3() }, uRefl: { value: null }, uReflMat: { value: new T.Matrix4() }, uReflOn: { value: 0 }, uSheen: { value: new T.Color() },
    // Light that falls off around the subject: where it is, how far it reaches, and how much of it there is.
    uFall: { value: new T.Vector4(0, 1, 0, 3) }, uFallK: { value: 0 },
    // For every surface: how often it repeats in a metre, how deep it is, how strong its light and dark, how much it changes the shine.
    uTex: { value: null }, uTexOn: { value: 0 },
    uTexK: { value: [[1, 0, 0, 0], [2.1, 2.6, 2.2, 0.2], [3.2, 2.4, 0.62, 0.2], [2.2, 3.2, 2.2, 0.2], [0.85, 2.2, 1.5, 0.5], [2.8, 1.6, 0.8, 0.45], [0.62, 1.5, 0.5, 0.25], [0.5, 0.9, 0.9, 0.2], [0.55, 1.1, 0.8, 0.25]].map(a => new T.Vector4(...a)) },
  }
  const NOISE = /* glsl */ `
    float h31(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p, p.yxz+33.33); return fract((p.x+p.y)*p.z); }
    float vn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
      return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
                 mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
    vec3 cap(vec3 c, float m){ return c*min(1., m/max(max(c.r,c.g),max(c.b,1e-4))); }
    float fbm(vec3 p){ return vn(p)*.55+vn(p*2.13+7.)*.28+vn(p*4.31+3.)*.17; }`
  const AIR = /* glsl */ `
    uniform vec3 uHor, uZen, uSunCol, uSunDir; uniform vec4 uFog; uniform float uTime, uStars;
    vec3 airColor(vec3 d){
      float up = smoothstep(-.04, .55, d.y);
      vec3 c = mix(uHor, uZen, up);
      float s = max(dot(d, uSunDir), 0.);
      return c + uSunCol*(pow(s, 6.)*.35 + pow(s, 48.)*.6);
    }
    vec3 airMix(vec3 c, vec3 wp, float keep){
      vec3 v = wp - cameraPosition; float dist = length(v); vec3 d = v/max(dist,1e-4);
      float hgt = exp(-max(wp.y,0.)*uFog.y);
      float f = 1.-exp(-dist*uFog.x*(.55+.45*hgt));
      if (uFog.z > .0005) { float a = abs(cameraPosition.y)*uFog.w, b = max(abs(wp.y),0.)*uFog.w, m = abs(a-b) < .02 ? exp(-a) : (exp(-a)-exp(-b))/(b-a);
        f = 1.-(1.-f)*exp(-max(dist-5.,0.)*uFog.z*.05*m*(.55+.55*vn(vec3(wp.x*.05+uTime*.05, wp.y*.3-uTime*.02, wp.z*.05))+.35*vn(vec3(wp.x*.17+uTime*.07, wp.y*.7, wp.z*.17)))); }
      return mix(c, airColor(vec3(d.x, max(d.y,0.)*.5, d.z)), clamp(f,0.,1.)*keep);
    }`

  /** Loads the pictures of the real surfaces, once. The first frame waits for them; without them everything is plain. */
  function loadSurfaces() {
    if (U.uTex.value) return
    const names = Object.keys(SURFACE)
    const tex = (U.uTex.value = new T.DataArrayTexture(new Uint8Array(names.length * 4).fill(128), 1, 1, names.length))
    tex.wrapS = tex.wrapT = T.RepeatWrapping
    tex.magFilter = T.LinearFilter
    tex.minFilter = T.LinearMipmapLinearFilter
    tex.generateMipmaps = true
    tex.anisotropy = 8
    tex.needsUpdate = true
    if (typeof Image === 'undefined' || window.YAP_PLAIN) return
    const hf = (window.__hf ??= {})
    ;(hf.buildReady ??= {}).surfaces = Promise.all(names.map(n => new Promise((done, fail) => {
      const img = new Image()
      img.onload = () => done(img)
      img.onerror = fail
      img.src = `surfaces/${n}.jpg`
    }))).then(all => {
      const N = all[0].naturalWidth, data = new Uint8Array(N * N * 4 * all.length), c = document.createElement('canvas')
      c.width = c.height = N
      const x = c.getContext('2d', { willReadFrequently: true })
      all.forEach((img, k) => {
        x.drawImage(img, 0, 0, N, N)
        data.set(x.getImageData(0, 0, N, N).data, k * N * N * 4)
      })
      tex.dispose()
      tex.image = { data, width: N, height: N, depth: all.length }
      tex.needsUpdate = true
      U.uTexOn.value = 1
      // The picture that is on the screen was drawn without them.
      if (lastTime !== null) onSeek(lastTime)
    }).catch(() => {})
  }
  const TEXTURE = /* glsl */ `
    uniform mediump sampler2DArray uTex; uniform float uTexOn; uniform vec4 uTexK[9];
    vec3 scan(vec2 uv, int k){ vec3 c = texture(uTex, vec3(uv, float(k-1))).rgb*255.; return vec3((128.-c.xy)/127., c.z/255.-.502); }
    // A surface laid on from three sides. ax says along which direction its length runs (0 x, 1 y, 2 z).
    // Gives how it rises along x, y and z, and in w how light or dark it is.
    vec4 laid(vec3 p, vec3 n, int k, float ax, float often){
      vec3 w = pow(abs(n), vec3(5.)); w /= w.x+w.y+w.z+1e-5; vec4 r = vec4(0.); p *= often;
      if (w.x>.03) { bool t = ax>1.5; vec3 c = scan(t ? p.yz : p.zy, k); r += w.x*vec4(0., t ? c.xy : c.yx, c.z); }
      if (w.y>.03) { bool t = ax<.5; vec3 c = scan((t ? p.zx : p.xz)+.37, k); r += w.y*(t ? vec4(c.y,0.,c.x,c.z) : vec4(c.x,0.,c.y,c.z)); }
      if (w.z>.03) { bool t = ax<.5; vec3 c = scan((t ? p.yx : p.xy)+.71, k); r += w.z*(t ? vec4(c.yx,0.,c.z) : vec4(c.xy,0.,c.z)); }
      return r; }
    // Tilts a normal by how the surface rises along q, wherever q has been moved or bent to.
    vec3 tilt(vec3 p, vec3 n, vec3 q, vec3 rise){ vec3 dx=dFdx(p), dy=dFdy(p), qx=dFdx(q), qy=dFdy(q);
      float big = sqrt((dot(dx,dx)+dot(dy,dy))/max(dot(qx,qx)+dot(qy,qy),1e-14));
      vec3 r1=cross(dy,n), r2=cross(n,dx); float det=dot(dx,r1);
      vec3 g=sign(det)*(dot(rise,qx)*r1+dot(rise,qy)*r2)*big; vec3 m=abs(det)*n-g; float l=length(m); return l>1e-20 ? m/l : n; }`

  /** Adds our own colour, feel, grain and air to one of three.js's lit materials. */
  function dress(mat, opts = {}) {
    loadSurfaces()
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, U, opts.uniforms || {})
      const surf = opts.surf !== false
      s.vertexShader = s.vertexShader
        .replace('#include <common>', `#include <common>\n${surf ? `attribute vec4 surf; varying vec4 vSurf; attribute float lay; flat varying float vLay; varying vec3 vNo; ${opts.rest ? 'attribute vec3 rest, restN;' : ''}` : ''} varying vec3 vWp; varying vec3 vOp;`)
        .replace('#include <project_vertex>', `#include <project_vertex>
          vec4 wp4 = vec4(transformed,1.);
          #ifdef USE_INSTANCING
            wp4 = instanceMatrix * wp4;
          #endif
          vWp = (modelMatrix * wp4).xyz; vOp = ${opts.rest ? 'rest' : 'position'}; ${surf ? `vSurf = surf; vLay = lay; vNo = ${opts.rest ? 'restN' : 'normal'};` : ''}`)
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>\n${surf ? 'varying vec4 vSurf; flat varying float vLay; varying vec3 vNo;' : ''} varying vec3 vWp; varying vec3 vOp; uniform vec3 uSheen; uniform vec3 uJit; uniform vec4 uFall; uniform float uFallK; ${NOISE} ${AIR}
          float fallOff(vec3 p){ return 1. - uFallK*.9*smoothstep(uFall.w*.55, uFall.w*2.3, distance(p, uFall.xyz)); } ${TEXTURE}
          vec3 bumpN(vec3 p, vec3 n, float h){ vec3 dx=dFdx(p), dy=dFdy(p); vec3 r1=cross(dy,n), r2=cross(n,dx); float det=dot(dx,r1);
            vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); vec3 q=abs(det)*n-g; float l=length(q); return l>1e-20 ? q/l : n; }
          ${opts.head || ''}`)
        .replace('#include <fog_fragment>', `gl_FragColor.rgb = airMix(gl_FragColor.rgb, vWp, ${opts.keep ?? '1.'});`)
      if (surf)
        s.fragmentShader = s.fragmentShader
          .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vSurf.x - real.w*uTexK[lay_].w*step(.5,float(lay_)), .05, 1.);')
          .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vSurf.y;')
          .replace('#include <color_fragment>', `#include <color_fragment>
            float far_ = length(vViewPosition);
            float gA = vSurf.w / (1. + far_*.12);
            int lay_ = uTexOn > .5 ? int(mod(vLay+.5, 16.)) : 0; float gn = 0.; vec4 real = vec4(0.);
            if (lay_ > 0) { real = laid(vOp, vNo, lay_, floor((vLay+.5)/16.), uTexK[lay_].x);
              diffuseColor.rgb *= (1. + real.w*uTexK[lay_].z)*(1. + (fbm(vOp*5.)-.5)*.14*vSurf.w); }
            else { gn = fbm(vOp*90.); diffuseColor.rgb *= 1. + (gn-.5)*.34*gA + (fbm(vOp*5.)-.5)*.22*vSurf.w; }`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
            if (lay_ > 0) normal = tilt(-vViewPosition, normal, vOp, real.xyz*uTexK[lay_].y);
            else if (gA > .02) normal = bumpN(-vViewPosition, normal, (gn*.75 + vn(vOp*31.)*.45)*.0021*gA);`)
          .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
            totalEmissiveRadiance += diffuseColor.rgb * vSurf.z;`)
          .replace('#include <opaque_fragment>', `float rimF = pow(1.-clamp(dot(normal, normalize(vViewPosition)),0.,1.), 3.);
            outgoingLight += uSheen * diffuseColor.rgb * rimF * smoothstep(.4,.8,vSurf.w) * 1.6;
            outgoingLight = cap((outgoingLight - totalEmissiveRadiance)*fallOff(vWp), 2.1) + totalEmissiveRadiance;
            #include <opaque_fragment>`)
      opts.patch?.(s)
    }
    mat.customProgramCacheKey = () => opts.key || 'solid'
    return mat
  }

  // Ground, walls and other big flat things: the pattern is worked out from where a point is, so it never blurs.
  const PATTERN = { plain: 0, asphalt: 1, planks: 2, tiles: 3, brick: 4, grass: 5, carpet: 6, concrete: 7, windows: 8, stripes: 9, path: 10 }
  const UNDER = { plain: [6, 0.62, 0.16, 0.5], asphalt: [8, 0.5, 0.75, 1.3], planks: [4, 0.8, 1.5, 1.6], brick: [6, 1.4, 0.5, 1.9], concrete: [6, 0.5, 0.6, 1.2], carpet: [3, 2.2, 1.1, 1.8], path: [8, 0.5, 0.6, 1.1], windows: [6, 0.4, 0.35, 0.8], tiles: [6, 0.5, 0.1, 0.12] }
  const PATTERN_HEAD = /* glsl */ `
    uniform vec4 uUnder; vec2 gUv;
    uniform int uPat; uniform vec3 uC1, uC2; uniform vec4 uPar; uniform float uReflOn; uniform sampler2D uRefl; uniform mat4 uReflMat;
    float gH, gR, gGlow, gWet;
    vec2 flatUv(vec3 p, vec3 n){ vec3 a=abs(n); return a.y>a.x&&a.y>a.z ? p.xz : (a.x>a.z ? vec2(p.z,p.y) : vec2(p.x,p.y)); }
    vec3 pattern(vec3 p, vec3 n){
      vec2 u = flatUv(p,n)/uPar.x; gH=0.; gR=uPar.y; gGlow=0.; gWet=0.; gUv=u;
      vec3 q = vec3(u,1.7);
      float big = fbm(q*.55), fine = vn(vec3(u*46.,2.));
      vec3 c = uC1*(1.+(big-.5)*.30);
      if(uPat==1){ float g=vn(vec3(u*70.,1.)); c*= .82+.36*g; gH=g*.5; float pud=smoothstep(.50,.66,fbm(vec3(u*.42,4.))); gWet=mix(.32,1.,pud); gR=mix(.6,.24,pud); c*=mix(.85,.55,pud); gH*=1.-pud; }
      else if(uPat==2){ vec2 k=vec2(u.x/1.6, u.y/.16); float row=floor(k.y); k.x+=h31(vec3(row,3.,1.)); vec2 id=vec2(floor(k.x),row); vec2 f=fract(k);
        float e=min(min(f.x,1.-f.x)*10.,min(f.y,1.-f.y)); float gap=smoothstep(0.,.035,e); float tone=h31(vec3(id,5.));
        gUv=vec2(u.y+tone*7.3, u.x+tone*3.1); float gr=uTexOn>.5 ? .5 : fbm(vec3(u.x*1.7+tone*30.,u.y*26.,tone*9.)); c=uC1*(.78+.34*tone)*(.80+.42*gr); c=mix(uC2,c,gap); gH=gap*.8+gr*.12; gR=uPar.y+gr*.15; gWet=.16; }
      else if(uPat==3){ vec2 f=fract(u/.6); vec2 id=floor(u/.6); float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)); float gap=smoothstep(.006,.016,e); c=mix(uC2,uC1*(.92+.14*h31(vec3(id,2.)))*(1.+(big-.5)*.12),gap); gH=gap; gR=mix(.9,uPar.y,gap); gWet=.5*gap; }
      else if(uPat==4){ vec2 k=vec2(u.x/.24,u.y/.08); float row=floor(k.y); k.x+=.5*mod(row,2.); vec2 id=vec2(floor(k.x),row), f=fract(k);
        float e=min(min(f.x,1.-f.x)*3.,min(f.y,1.-f.y)); float gap=smoothstep(.05,.16,e+ (fine-.5)*.05); c=mix(uC2,uC1*(.70+.55*h31(vec3(id,8.)))*(.86+.28*fine),gap); gH=gap+fine*.18; gR=.92; }
      else if(uPat==5){ float g=fbm(vec3(u*9.,1.)); c=mix(uC2,uC1,g*1.2)*(.75+.5*vn(vec3(u*60.,3.))); gH=vn(vec3(u*60.,3.)); gR=.95; }
      else if(uPat==6){ float g=vn(vec3(u*150.,1.)); c*=.8+.4*g; gH=g*.6; gR=.98; }
      else if(uPat==7){ c*=.86+.22*fine; vec2 f=fract(u/2.4); float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)); c*=mix(.7,1.,smoothstep(.0,.008,e)); gH=fine*.25+big*.4; gR=mix(uPar.y,.95,.5); gWet=.12; }
      else if(uPat==8){ if(abs(n.y)<.5){ vec2 k=u/vec2(1.5,1.9); vec2 id=floor(k), f=fract(k); float rnd=h31(vec3(id, floor(dot(n.xz,vec2(3.,7.))+2.5)+uPar.z));
            float win=smoothstep(.16,.19,f.x)*smoothstep(.16,.19,1.-f.x)*smoothstep(.2,.23,f.y)*smoothstep(.16,.19,1.-f.y);
            float lit=step(1.-uPar.w,rnd); float mul=smoothstep(.0,.012,abs(f.x-.5)-.012)*smoothstep(.0,.012,abs(f.y-.62)-.010); float cur=step(.62,fract(rnd*17.))*step(abs(f.x-.5)-.17+.05*fract(rnd*5.),.18*fract(rnd*7.));
            c=mix(c*(.9+.2*fine),uC1*.22,win*mul); float sill=smoothstep(.14,.12,abs(f.x-.5)-.24)*step(abs(f.y-.185),.02); c=mix(c,uC1*1.7,sill*(1.-win));
            gGlow=win*mul*lit*(.22+.75*fract(rnd*37.))*mix(1.,.45,cur)*(.55+.75*f.y); gR=mix(.9,.15,win); gH=(1.-win)*.6; } }
      else if(uPat==9){ float s=smoothstep(-.02,.02,abs(fract(u.x/.5)-.5)-.25); c=mix(uC1,uC2,s); gR=.9; }
      else if(uPat==10){ c*=.9+.2*fine; float l=smoothstep(.055,.045,abs(u.x))*step(.42,fract(u.y/3.)); c=mix(c,uC2,l*.9); float g=vn(vec3(u*70.,1.)); c*=.82+.36*g; gH=g*.4; gR=.8; gWet=.2; }
      return c;
    }`
  function groundMat(pattern, o = {}) {
    const c1 = col(o.color ?? 'concrete')
    const c2 = o.color2 ? col(o.color2) : c1.clone().multiplyScalar(pattern === 'windows' ? 1 : 0.42)
    const rough = { plain: 0.9, planks: 0.42, tiles: 0.3, concrete: 0.75, path: 0.8 }[pattern] ?? 0.85
    const own = { uPat: { value: PATTERN[pattern] ?? 0 }, uC1: { value: c1 }, uC2: { value: c2 }, uPar: { value: new T.Vector4(o.scale ?? 1, o.rough ?? rough, o.seed ?? 1, o.lit ?? 0.35) }, uGlowC: { value: col(o.glow ?? 'accent') }, uMirror: { value: o.mirror ?? 0 }, uUnder: { value: new T.Vector4(...(UNDER[pattern] ?? [0, 1, 0, 0])) } }
    const m = dress(new T.MeshStandardMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: o.under ?? 0, polygonOffsetUnits: (o.under ?? 0) * 8 }), {
      key: 'ground', surf: false, uniforms: own, head: `${PATTERN_HEAD}\n uniform vec3 uGlowC; uniform float uMirror;`,
      patch(s) {
        s.fragmentShader = s.fragmentShader
          .replace('#include <color_fragment>', `vec3 wn = normalize(cross(dFdx(vWp), dFdy(vWp))); diffuseColor.rgb = pattern(vWp, wn); vec3 real = vec3(0.);
            vec2 flat_ = flatUv(vWp, wn)/uPar.x;
            if (uTexOn > .5 && uUnder.x > .5) { bool turned = uPat==2; vec2 gx = dFdx(flat_)*uUnder.y, gy = dFdy(flat_)*uUnder.y;
              vec3 c = textureGrad(uTex, vec3(gUv*uUnder.y, uUnder.x-1.), turned ? gx.yx : gx, turned ? gy.yx : gy).rgb*255.;
              real = vec3((128.-c.xy)/127., c.z/255.-.502); if (turned) real.xy = real.yx;
              float dry = uPat==1 ? clamp((gWet < .5 ? 1. : 1.4-gWet), .25, 1.) : 1.;
              diffuseColor.rgb *= 1. + real.z*uUnder.z*dry*(1.-.8*step(.001,gGlow)); real.xy *= uUnder.w*dry; gR = gR - real.z*.3*dry; }`)
          .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gR,.05,1.);')
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
            normal = bumpN(-vViewPosition, normal, gH*.006/(1.+length(vViewPosition)*.08));
            if (uUnder.x > .5) normal = tilt(-vViewPosition, normal, vec3(flat_, 0.), vec3(real.xy, 0.));`)
          .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += uGlowC*gGlow*uPar.w*3.2;')
          // The edge light stands opposite the camera, so on flat ground it would only make a glaring spot.
          .replace('#include <lights_fragment_begin>', T.ShaderChunk.lights_fragment_begin.replace('DirectionalLight directionalLight;', 'DirectionalLight directionalLight; vec3 lampShine = reflectedLight.directSpecular;'))
          .replace('#include <lights_fragment_maps>', 'reflectedLight.directSpecular = cap(mix(lampShine, reflectedLight.directSpecular, .1), .1 + .2*gWet);\n#include <lights_fragment_maps>')
          .replace('#include <opaque_fragment>', `
            outgoingLight = cap((outgoingLight - totalEmissiveRadiance)*fallOff(vWp), 1.8) + totalEmissiveRadiance;
            if (uReflOn*uMirror > .001 && wn.y > .7 && abs(vWp.y) < .03) {
              vec3 V = normalize(cameraPosition - vWp);
              float fr = .05 + .95*pow(1.-clamp(V.y,0.,1.), 4.);
              vec4 rp = uReflMat*vec4(vWp,1.); vec2 ru = rp.xy/rp.w;
              float blur = .004 + gR*.05; vec2 wob = (vec2(vn(vec3(vWp.xz*24.,uTime*.6)), vn(vec3(vWp.zx*24.,9.+uTime*.6)))-.5)*(.02*gR+.004);
              ru += uJit.xy*blur*vec2(.45,1.6) + wob;
              vec3 re = texture2D(uRefl, ru).rgb;
              outgoingLight += cap(re, 2.2)*fr*clamp(gWet*uMirror,0.,1.)*1.25;
            }
            #include <opaque_fragment>`)
      },
    })
    m.userData.own = own
    return m
  }

  // Lamps close to a wall would burn it white: their light stops growing within the last metre.
  T.ShaderChunk.lights_pars_begin = T.ShaderChunk.lights_pars_begin.replace(/1\.0 \/ max\( pow\( lightDistance, decayExponent \), 0\.01 \)/, '1.0 / ( 0.7 + pow( lightDistance, decayExponent ) )')
  const MATS = {}
  const mats = () => {
    if (MATS.solid) return MATS
    MATS.solid = dress(new T.MeshStandardMaterial({ vertexColors: true }))
    MATS.body = dress(new T.MeshStandardMaterial({ vertexColors: true }), { key: 'body', rest: true })
    MATS.two = dress(new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide }), { key: 'two' })
    // Glass shows only what it mirrors, more at a flat angle.
    MATS.glass = new T.ShaderMaterial({
      uniforms: U, transparent: true, depthWrite: false, side: T.DoubleSide,
      vertexShader: 'varying vec3 vP, vN; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec3 vP, vN; ${NOISE} ${AIR} void main(){ vec3 d=normalize(vP-cameraPosition); vec3 n=normalize(vN); float c=abs(dot(d,n)); float f=.05+.95*pow(1.-c,4.); vec3 r=reflect(d,n);
        float streak=smoothstep(.62,.66,fract(dot(vP,vec3(.35,.55,.35))*.62))*.06; vec3 col=airColor(vec3(r.x,abs(r.y),r.z))*1.6+vec3(.05,.06,.075); gl_FragColor=vec4(col, clamp(f*.8+.05+streak,0.,.75)); }`,
    })
    return MATS
  }
  /** Something that shines by itself. power is how bright it looks (1 = white paper in light, 6 = a lamp). */
  function glowMat(color, power = 4, o = {}) {
    const m = dress(new T.MeshBasicMaterial({ color: 0xffffff, side: o.two ? T.DoubleSide : T.FrontSide, map: o.map || null, transparent: !!o.clear, depthWrite: !o.clear }), { surf: false, key: `glow${o.map ? 'm' : ''}`, keep: '.45' })
    m.userData.base = col(color)
    m.color.copy(m.userData.base).multiplyScalar(power)
    return m
  }

  // ---------------------------------------------------------------- shapes
  const seg = (o, d) => max(3, Math.round(d * (o.detail ?? 1)))
  function boxGeo(w, h, d, r, k = 4) {
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4)
    if (r < 0.0015) return new T.BoxGeometry(w, h, d)
    const n = 2 * k + 2
    const pos = []
    const nor = []
    const idx = []
    const g = i => (i <= k ? -Math.tan((1 - i / k) * (PI / 4)) : Math.tan(((i - k - 1) / k) * (PI / 4)))
    const c = [w / 2 - r, h / 2 - r, d / 2 - r]
    for (let axis = 0; axis < 3; axis++)
      for (const s of [-1, 1]) {
        const u = (axis + 1) % 3
        const v = (axis + 2) % 3
        const base = pos.length / 3
        for (let j = 0; j < n; j++)
          for (let i = 0; i < n; i++) {
            const nn = [0, 0, 0]
            nn[axis] = s
            nn[u] = g(i)
            nn[v] = g(j)
            const l = hypot(...nn)
            const p = [0, 0, 0]
            p[axis] = s * c[axis] + (r * nn[axis]) / l
            p[u] = (i <= k ? -1 : 1) * c[u] + (r * nn[u]) / l
            p[v] = (j <= k ? -1 : 1) * c[v] + (r * nn[v]) / l
            pos.push(...p)
            nor.push(nn[0] / l, nn[1] / l, nn[2] / l)
          }
        for (let j = 0; j < n - 1; j++)
          for (let i = 0; i < n - 1; i++) {
            const a = base + j * n + i
            if (s > 0) idx.push(a, a + 1, a + n + 1, a, a + n + 1, a + n)
            else idx.push(a, a + n + 1, a + 1, a, a + n, a + n + 1)
          }
      }
    return raw(pos, nor, idx)
  }
  function raw(pos, nor, idx) {
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3))
    g.setIndex(idx)
    return g
  }
  /** Rounds the look of hard-edged geometry: corners softer than the angle are shaded as one surface. */
  function soften(geo, angle = 48) {
    const g = geo.index ? geo.toNonIndexed() : geo
    const p = g.attributes.position
    const n = p.count
    const face = []
    const at = new Map()
    const a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3()
    for (let i = 0; i < n; i += 3) {
      a.fromBufferAttribute(p, i)
      b.fromBufferAttribute(p, i + 1)
      c.fromBufferAttribute(p, i + 2)
      const f = b.sub(a).cross(c.sub(a)).clone()
      face.push(f)
      for (let k = 0; k < 3; k++) {
        const key = `${Math.round(p.getX(i + k) * 5000)},${Math.round(p.getY(i + k) * 5000)},${Math.round(p.getZ(i + k) * 5000)}`
        if (!at.has(key)) at.set(key, [])
        at.get(key).push(i / 3)
      }
    }
    const unit = face.map(f => f.clone().normalize())
    const lim = cos(angle * DEG)
    const nor = new Float32Array(n * 3)
    for (let i = 0; i < n; i++) {
      const f = floor(i / 3)
      const key = `${Math.round(p.getX(i) * 5000)},${Math.round(p.getY(i) * 5000)},${Math.round(p.getZ(i) * 5000)}`
      a.set(0, 0, 0)
      for (const o of at.get(key)) if (unit[o].dot(unit[f]) >= lim) a.add(face[o])
      a.normalize()
      nor.set([a.x, a.y, a.z], i * 3)
    }
    const out = new T.BufferGeometry()
    out.setAttribute('position', p.clone())
    out.setAttribute('normal', new T.BufferAttribute(nor, 3))
    return out
  }
  /** A skin over rings of points. Each ring has the same number of points and goes once around. */
  function loftGeo(rings, { closeA = true, closeB = true } = {}) {
    const nv = rings.length
    const nu = rings[0].length
    const pos = []
    const idx = []
    for (const r of rings) for (const p of r) pos.push(p[0], p[1], p[2])
    for (let v = 0; v < nv - 1; v++)
      for (let u = 0; u < nu; u++) {
        const a = v * nu + u
        const b = v * nu + ((u + 1) % nu)
        idx.push(a, b, b + nu, a, b + nu, a + nu)
      }
    const cap = (ring, flip) => {
      const c = ring.reduce((s, p) => [s[0] + p[0] / nu, s[1] + p[1] / nu, s[2] + p[2] / nu], [0, 0, 0])
      const base = pos.length / 3
      pos.push(...c)
      for (const p of ring) pos.push(...p)
      for (let u = 0; u < nu; u++) flip ? idx.push(base, base + 1 + ((u + 1) % nu), base + 1 + u) : idx.push(base, base + 1 + u, base + 1 + ((u + 1) % nu))
    }
    if (closeA) cap(rings[0], true)
    if (closeB) cap(rings[nv - 1], false)
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    g.setIndex(idx)
    g.computeVertexNormals()
    return g
  }
  const ringY = (y, a, b, o = {}) => {
    const n = o.n ?? 28
    const e = 2 / (o.square ?? 2.3)
    return Array.from({ length: n }, (_, k) => {
      const t = -(k / n) * PI * 2
      const c = cos(t), s = sin(t)
      return [(o.x ?? 0) + a * Math.sign(c) * abs(c) ** e, y, (o.z ?? 0) + b * Math.sign(s) * abs(s) ** e]
    })
  }
  /** Turned on a lathe: points are [radius, height] from bottom to top. */
  function latheGeo(points, n = 40) {
    const pts = []
    points.forEach((p, k) => {
      const q = points[k + 1]
      pts.push(p)
      if (!q) return
      // Keep flats flat: a second point close to each end of a long straight piece.
      const l = hypot(q[0] - p[0], q[1] - p[1])
      if (l > 0.02) pts.push([lerp(p[0], q[0], 0.004 / l), lerp(p[1], q[1], 0.004 / l)], [lerp(q[0], p[0], 0.004 / l), lerp(q[1], p[1], 0.004 / l)])
    })
    return new T.LatheGeometry(pts.map(p => new T.Vector2(max(p[0], 0), p[1])), n)
  }
  function cylGeo(r, h, r2 = r, bevel = 0.02, n = 40) {
    bevel = min(bevel, r * 0.6 || 1, r2 * 0.6 || 1, h / 2.2)
    const pts = [[0, -h / 2]]
    for (let k = 0; k <= 4; k++) pts.push([r - bevel + bevel * sin((k / 4) * PI * 0.5), -h / 2 + bevel - bevel * cos((k / 4) * PI * 0.5)])
    for (let k = 0; k <= 4; k++) pts.push([r2 - bevel + bevel * cos((k / 4) * PI * 0.5), h / 2 - bevel + bevel * sin((k / 4) * PI * 0.5)])
    pts.push([0, h / 2])
    return latheGeo(pts, n)
  }
  /** A flat outline given a thickness. Corners of the outline can be rounded; the edges always are. */
  function slabGeo(points, depth, { round = 0, bevel = 0.02, holes = [], soft = 48, curve = false } = {}) {
    const draw = (path, pts, r) => {
      if (curve) {
        const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[1], 0)), true, 'centripetal').getPoints(pts.length * 8)
        c.forEach((p, k) => (k ? path.lineTo(p.x, p.y) : path.moveTo(p.x, p.y)))
        return path
      }
      const n = pts.length
      pts.forEach((p, k) => {
        const a = pts[(k + n - 1) % n], b = pts[(k + 1) % n]
        const la = hypot(a[0] - p[0], a[1] - p[1]), lb = hypot(b[0] - p[0], b[1] - p[1])
        const q = min(p[2] ?? r, la / 2, lb / 2)
        const s = [p[0] + ((a[0] - p[0]) / la) * q, p[1] + ((a[1] - p[1]) / la) * q]
        const e = [p[0] + ((b[0] - p[0]) / lb) * q, p[1] + ((b[1] - p[1]) / lb) * q]
        k ? path.lineTo(...s) : path.moveTo(...s)
        if (q > 0) path.quadraticCurveTo(p[0], p[1], ...e)
      })
      path.closePath()
      return path
    }
    const shape = draw(new T.Shape(), points, round)
    for (const h of holes) shape.holes.push(draw(new T.Path(), h, h.round ?? 0))
    bevel = min(bevel, depth / 2.1)
    const g = new T.ExtrudeGeometry(shape, { depth: depth - bevel * 2, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: bevel > 0.004 ? 4 : 1, curveSegments: 10, bevelEnabled: bevel > 0 })
    g.translate(0, 0, -depth / 2 + bevel)
    return soften(g, soft)
  }
  function tubeGeo(points, r, { n = 14, steps, closed = false } = {}) {
    const curve = new T.CatmullRomCurve3(points.map(vec), closed, 'centripetal')
    const m = steps ?? max(8, points.length * 8)
    const rad = typeof r === 'function' ? r : () => r
    const fr = curve.computeFrenetFrames(m, closed)
    const rings = []
    const ring = (p, k, q) => Array.from({ length: n }, (_, i) => {
      const a = (i / n) * PI * 2
      const N = fr.normals[k], B = fr.binormals[k]
      const c = cos(a) * q, s = sin(a) * q
      return [p.x + N.x * c + B.x * s, p.y + N.y * c + B.y * s, p.z + N.z * c + B.z * s]
    })
    if (!closed) for (const e of [0.97, 0.75, 0.4]) rings.push(ring(curve.getPointAt(0).addScaledVector(fr.tangents[0], -rad(0) * e), 0, rad(0) * sqrt(1 - e * e)))
    for (let k = 0; k <= m; k++) rings.push(ring(curve.getPointAt(k / m), k, rad(k / m)))
    if (!closed) for (const e of [0.4, 0.75, 0.97]) rings.push(ring(curve.getPointAt(1).addScaledVector(fr.tangents[m], rad(1) * e), m, rad(1) * sqrt(1 - e * e)))
    return loftGeo(rings, { closeA: !closed, closeB: !closed })
  }

  /** Puts simple rounded shapes together into one solid thing. Every shape takes { at, rot, color, mat, glow, size }. */
  class Model {
    constructor(o = {}) {
      this.o = o
      this.parts = []
      this.m = new T.Matrix4()
    }
    add(geo, o = {}) {
      const g = geo.index ? geo : geo
      const m = new T.Matrix4()
      const s = Array.isArray(o.size) ? o.size : [o.size ?? 1, o.size ?? 1, o.size ?? 1]
      const r = o.rot ?? [0, 0, 0]
      m.compose(vec(o.at ?? [0, 0, 0]), new T.Quaternion().setFromEuler(new T.Euler(r[0] * DEG, r[1] * DEG, r[2] * DEG, 'YXZ')), new T.Vector3(...s))
      this.parts.push({ g, m, c: col(o.color ?? this.o.color ?? 'grey'), f: feel(o.mat ?? this.o.mat ?? 'matte'), glow: o.glow, tint: o.tint })
      return this
    }
    box(w, h, d, o = {}) { return this.add(boxGeo(w, h, d, o.r ?? min(w, h, d) * 0.12), o) }
    cyl(r, h, o = {}) { return this.add(cylGeo(r, h, o.r2 ?? r, o.bevel ?? min(r, h) * 0.15, o.n ?? 40), o) }
    ball(r, o = {}) { return this.add(new T.SphereGeometry(r, seg(o, 36), seg(o, 24)), o) }
    ring(R, r, o = {}) { return this.add(new T.TorusGeometry(R, r, seg(o, 14), seg(o, 48), (o.arc ?? 360) * DEG), o) }
    tube(points, r, o = {}) { return this.add(tubeGeo(points, r, o), o) }
    lathe(points, o = {}) { return this.add(latheGeo(points, o.n ?? 48), o) }
    slab(points, depth, o = {}) { return this.add(slabGeo(points, depth, o), o) }
    loft(rings, o = {}) { return this.add(loftGeo(rings, o), o) }
    /** One mesh with everything in it. */
    mesh(o = {}) {
      let nv = 0
      let ni = 0
      for (const p of this.parts) {
        nv += p.g.attributes.position.count
        ni += p.g.index ? p.g.index.count : p.g.attributes.position.count
      }
      const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), color = new Float32Array(nv * 3), surf = new Float32Array(nv * 4), lay = new Float32Array(nv)
      const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni)
      const v = new T.Vector3()
      const nm = new T.Matrix3()
      let a = 0
      let b = 0
      for (const p of this.parts) {
        const P = p.g.attributes.position, N = p.g.attributes.normal
        nm.getNormalMatrix(p.m)
        const flip = p.m.determinant() < 0
        const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]
        for (let i = 0; i < P.count; i++) {
          v.fromBufferAttribute(P, i).applyMatrix4(p.m)
          for (let q = 0; q < 3; q++) (lo[q] = min(lo[q], v.getComponent(q))), (hi[q] = max(hi[q], v.getComponent(q)))
          pos.set([v.x, v.y, v.z], (a + i) * 3)
          const c = p.tint ? p.tint(v, p.c) : p.c
          color.set([c.r, c.g, c.b], (a + i) * 3)
          v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize()
          nor.set([v.x, v.y, v.z], (a + i) * 3)
          surf.set([p.f[0], p.f[1], p.glow ?? p.f[2], p.f[3]], (a + i) * 4)
        }
        if (p.f[4]) {
          // The grain of wood runs along a board.
          const size = hi.map((h, q) => h - lo[q]), along = p.f[4] === SURFACE.oak ? size.indexOf(max(...size)) : 1
          lay.fill(p.f[4] + 16 * along, a, a + P.count)
        }
        const n = p.g.index ? p.g.index.count : P.count
        for (let i = 0; i < n; i++) {
          const k = flip ? i - (i % 3) + (2 - (i % 3)) : i
          idx[b + i] = a + (p.g.index ? p.g.index.getX(k) : k)
        }
        a += P.count
        b += n
      }
      const g = new T.BufferGeometry()
      g.setAttribute('position', new T.BufferAttribute(pos, 3))
      g.setAttribute('normal', new T.BufferAttribute(nor, 3))
      g.setAttribute('color', new T.BufferAttribute(color, 3))
      g.setAttribute('surf', new T.BufferAttribute(surf, 4))
      g.setAttribute('lay', new T.BufferAttribute(lay, 1))
      g.setIndex(new T.BufferAttribute(idx, 1))
      const mesh = new T.Mesh(g, o.two ? mats().two : mats().solid)
      mesh.castShadow = o.cast ?? true
      mesh.receiveShadow = true
      return mesh
    }
  }
  Kit.model = o => new Model(o)

  // ---------------------------------------------------------------- the one renderer all scenes share
  let GPU = null
  const halton = (i, b) => {
    let f = 1, r = 0
    for (i += 1; i > 0; i = floor(i / b)) r += (f /= b) * (i % b)
    return r
  }
  function gpu() {
    if (GPU) return GPU
    const canvas = document.createElement('canvas')
    canvas.width = W
    canvas.height = H
    const r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true })
    r.setPixelRatio(1)
    const gl = r.getContext(), card = gl.getExtension('WEBGL_debug_renderer_info')
    const slow = /swiftshader|llvmpipe|software/i.test(card ? gl.getParameter(card.UNMASKED_RENDERER_WEBGL) : '')
    r.setSize(W, H, false)
    r.outputColorSpace = T.LinearSRGBColorSpace
    r.toneMapping = T.NoToneMapping
    r.shadowMap.enabled = true
    r.shadowMap.type = T.PCFShadowMap
    r.autoClear = false
    const rt = (w, h, depth) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: !!depth, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false })
    const g = (GPU = { r, slow, canvas, main: rt(W, H, true), sum: rt(W, H), refl: rt(W / 2, H / 2, true), bloom: [], up: [] })
    for (let k = 1; k <= 6; k++) {
      g.bloom.push(rt(ceil(W / 2 ** k), ceil(H / 2 ** k)))
      g.up.push(rt(ceil(W / 2 ** k), ceil(H / 2 ** k)))
    }
    const quad = new T.Mesh(new T.BufferGeometry(), null)
    quad.geometry.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3))
    quad.frustumCulled = false
    const qs = new T.Scene()
    qs.add(quad)
    const qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    const pass = (frag, uniforms, extra = {}) => new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms, vertexShader: 'varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 vUv; ${frag}`, ...extra })
    g.blit = (mat, target) => {
      quad.material = mat
      r.setRenderTarget(target)
      r.render(qs, qc)
    }
    // Each picture is softened a little where it is out of focus, so a dozen of them melt into one smooth blur.
    g.main.depthTexture = new T.DepthTexture(W, H, T.UnsignedIntType)
    g.add = pass(`uniform sampler2D a, d; uniform float k; uniform vec4 lens;
      void main(){ float z = lens.x*lens.y/(lens.y-texture2D(d,vUv).r*(lens.y-lens.x)); float r = min(lens.w*abs(z-lens.z)/z, 14.);
        vec3 c = texture2D(a,vUv).rgb; if (!(c.r+c.g+c.b < 1e6)) c = vec3(0.); c *= min(1., 24./max(max(c.r,c.g),max(c.b,1e-4))); c /= 1.+.5*max(c.r,max(c.g,c.b));
        if (r > .5) { vec3 s = c*1.5; for (int i=0;i<8;i++) { float t = float(i)*.7854+.3; vec3 q = texture2D(a, vUv+vec2(cos(t),sin(t))*r*(i%2==0?1.:.6)/vec2(${W}., ${H}.)).rgb; if (!(q.r+q.g+q.b < 1e6)) q = c; q *= min(1., 24./max(max(q.r,q.g),max(q.b,1e-4))); s += q/(1.+.5*max(q.r,max(q.g,q.b))); } c = s/9.5; }
        gl_FragColor = vec4(c*k, 1.); }`, { a: { value: null }, d: { value: null }, k: { value: 1 }, lens: { value: new T.Vector4() } }, { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation })
    // Lamps are squeezed while the pictures are added up and stretched back here, which keeps their edges smooth.
    g.back = pass('uniform sampler2D a; void main(){ vec3 c = texture2D(a,vUv).rgb; gl_FragColor = vec4(c/max(.05, 1.-.5*max(c.r,max(c.g,c.b))), 1.); }', { a: { value: null } })
    g.down = pass(`uniform sampler2D a; uniform vec2 px; uniform float first;
      void main(){ vec3 c=vec3(0.); float w=0.; for(int y=-1;y<=2;y++) for(int x=-1;x<=2;x++){ vec3 s=texture2D(a,vUv+(vec2(x,y)-.5)*px).rgb; float l=max(s.r,max(s.g,s.b)); float k=first>.5 ? 1./(1.+l*.35) : 1.; c+=s*k; w+=k; }
        c/=w; if(first>.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.85,2.4,l); } gl_FragColor=vec4(c,1.); }`, { a: { value: null }, px: { value: new T.Vector2() }, first: { value: 0 } })
    g.grow = pass(`uniform sampler2D a, b; uniform vec2 px; uniform float k;
      void main(){ vec3 c=texture2D(b,vUv).rgb; vec3 s=vec3(0.); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) s+=texture2D(a,vUv+vec2(x,y)*px).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.; gl_FragColor=vec4(c+s*k,1.); }`, { a: { value: null }, b: { value: null }, px: { value: new T.Vector2() }, k: { value: 1 } })
    g.final = pass(/* glsl */ `
      uniform sampler2D a, b; uniform float gain, glow, frame, dim, sat, vig; uniform vec3 shadowTint, lightTint; uniform vec4 flashC;
      float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      vec3 film(vec3 x){ x=max(x,0.); vec3 y=(x*(2.36*x+.035))/(x*(2.28*x+.62)+.13); return clamp(y,0.,1.); }
      void main(){
        vec3 c = texture2D(a,vUv).rgb + texture2D(b,vUv).rgb*glow;
        c *= gain;
        vec2 p = (vUv-vec2(.5,.635))*vec2(1.,1.35); float v = 1.-smoothstep(.34,1.02,length(p))*vig; c*=v;
        c *= mix(1., .62, smoothstep(.36,.10,vUv.y));
        float l0 = dot(c,vec3(.2126,.7152,.0722)); c = mix(c, vec3(l0), smoothstep(1.5,7.,l0)*.55);
        c = film(c);
        float l = dot(c,vec3(.2126,.7152,.0722));
        c = mix(vec3(l), c, sat);
        c *= mix(shadowTint, lightTint, smoothstep(0.,.75,l));
        c += (shadowTint-1.)*.012 + .004;
        c = mix(c, flashC.rgb, flashC.a) * dim;
        c = mix(12.92*c, 1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055, step(vec3(.0031308),c));
        c += (h(gl_FragCoord.xy+vec2(frame*17.3, frame*5.1))-.5)*.016;
        gl_FragColor = vec4(c,1.);
      }`, { a: { value: null }, b: { value: null }, gain: { value: 1 }, glow: { value: 0.09 }, frame: { value: 0 }, dim: { value: 1 }, sat: { value: 1.06 }, vig: { value: 0.55 }, shadowTint: { value: new T.Vector3(1, 1, 1) }, lightTint: { value: new T.Vector3(1, 1, 1) }, flashC: { value: new T.Vector4(1, 1, 1, 0) } })

    // Something for shiny things to mirror: a dark room with a warm window, a cool strip and a soft ceiling.
    const env = new T.Scene()
    const emit = (c, k, w, h, p, d = 1) => {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide }))
      m.position.set(...p)
      m.lookAt(0, 0, 0)
      env.add(m)
    }
    env.add(new T.Mesh(new T.SphereGeometry(50, 24, 16), new T.MeshBasicMaterial({ color: 0x232831, side: T.BackSide })))
    emit('#ffd9ae', 7, 9, 14, [16, 9, 14])
    emit('#a9c6ff', 6, 3, 18, [-20, 6, -9])
    emit('#dfe6f2', 1.8, 22, 22, [0, 26, 2])
    emit('#a9c6ff', 3, 16, 2, [6, 5, -24])
    emit('#14151a', 1, 60, 60, [0, -12, 0])
    const pm = new T.PMREMGenerator(r)
    g.env = pm.fromScene(env, 0.02).texture

    // The lights. The same small set for every place, so nothing has to be prepared again between scenes.
    const rig = (g.rig = new T.Group())
    const sun = (size, soft) => {
      const l = new T.DirectionalLight(0xffffff, 1)
      l.castShadow = true
      l.shadow.mapSize.set(size, size)
      l.shadow.radius = soft
      rig.add(l, l.target)
      return l
    }
    g.key = sun(2048, 2.2)
    g.sky = sun(1536, 3)
    g.rim = new T.DirectionalLight(0xffffff, 1)
    rig.add(g.rim, g.rim.target)
    // A little light from next to the camera, so a face under a lamp can always be read.
    g.fill = new T.DirectionalLight(0xffffff, 0.3)
    rig.add(g.fill, g.fill.target)
    g.spots = [0, 1, 2, 3, 4].map(k => {
      const l = new T.SpotLight(0xffffff, 0, 30, 0.7, 0.85, 1.7)
      l.castShadow = k < 2
      l.shadow.mapSize.set(1024, 1024)
      l.shadow.radius = 2.5
      l.shadow.bias = -0.0006
      l.shadow.normalBias = 0.02
      rig.add(l, l.target)
      return l
    })
    g.points = [0, 1, 2, 3].map(() => {
      const l = new T.PointLight(0xffffff, 0, 14, 1.8)
      rig.add(l)
      return l
    })
    g.hemi = new T.HemisphereLight(0xffffff, 0x222222, 0.2)
    rig.add(g.hemi)
    return g
  }

  // ---------------------------------------------------------------- kinds of light. Colours lean on the palette of the video.
  const LIGHT = {
    // from: which side the main light comes from (0 = from the front, 90 = from the right), up: how high, soft: size of the lamp
    night: { key: 0.85, keyC: ['#ffc48a', 0.35], from: 38, up: 36, soft: 3, sky: 0.42, skyC: ['second', 0.7], rim: 2.3, rimC: '#9cc0ff', zen: 0.35, hor: 0.55, warm: 0.05, fog: 0.028, env: 0.3, stars: 1, gain: 1.12 },
    dusk: { key: 2.3, keyC: ['#ff9d5c', 0.45], from: 62, up: 15, soft: 3.5, sky: 0.62, skyC: ['second', 0.6], rim: 1.7, rimC: '#8fb2ff', zen: 0.5, hor: 1.0, warm: 0.7, fog: 0.0125, env: 0.45, stars: 0.25, gain: 1.05 },
    dawn: { key: 2.7, keyC: ['#ffbf85', 0.4], from: -58, up: 20, soft: 3.5, sky: 0.85, skyC: ['second', 0.45], rim: 1.5, rimC: '#a9c4ff', zen: 0.7, hor: 1.25, warm: 0.62, fog: 0.012, env: 0.5, stars: 0, gain: 1.05 },
    day: { key: 3.2, keyC: ['#ffe3bd', 0.15], from: 42, up: 46, soft: 2, sky: 1.25, skyC: ['#a9c8ea', 0.2], rim: 1.2, rimC: '#c5daff', zen: 1.5, hor: 1.9, air: ['#4f8fd0', 0.6], warm: 0.2, fog: 0.008, env: 0.6, stars: 0, gain: 0.98 },
    golden: { key: 3.4, keyC: ['#ffb871', 0.3], from: 153, up: 15, soft: 2.5, sky: 0.95, skyC: ['#a9bfe0', 0.25], rim: 1.1, rimC: '#ffd2a4', zen: 0.95, hor: 1.7, air: ['#7f9cc4', 0.45], warm: 0.95, fog: 0.012, env: 0.55, stars: 0, gain: 1.0 },
    moonlit: { key: 1.0, keyC: ['#a9c2ff', 0.05], from: 48, up: 34, soft: 2.5, sky: 0.5, skyC: ['#8fa8e8', 0.1], rim: 1.2, rimC: '#9cb8ff', zen: 0.42, hor: 0.62, air: ['#4a5a9a', 0.5], warm: 0.02, fog: 0.014, env: 0.24, stars: 1, gain: 1.1 },
    inside: { key: 1.9, keyC: ['#ffd0a0', 0.25], from: 34, up: 52, soft: 5, sky: 0.55, skyC: ['second', 0.5], rim: 1.5, rimC: '#9cc0ff', zen: 0.25, hor: 0.35, warm: 0.1, fog: 0.012, env: 0.4, stars: 0, gain: 1.08 },
    dim: { key: 0.55, keyC: ['#ffc48a', 0.35], from: 34, up: 48, soft: 5, sky: 0.32, skyC: ['second', 0.65], rim: 1.7, rimC: '#8fb4ff', zen: 0.2, hor: 0.3, warm: 0.05, fog: 0.016, env: 0.24, stars: 0, gain: 1.12 },
    studio: { key: 2.5, keyC: ['#ffdcb5', 0.2], from: 40, up: 48, soft: 6, sky: 0.7, skyC: ['second', 0.4], rim: 2.2, rimC: '#a5c6ff', zen: 0.32, hor: 0.6, warm: 0.12, fog: 0.022, env: 0.55, stars: 0, gain: 1.05 },
    // Two lights that disagree, and the dark behind them: one warm lamp from the side, the cold night from the other, hardly any
    // light in between. `from` goes by the camera at the start of the scene. For the moments that matter.
    lamplight: { key: 2.9, keyC: ['#ffb277', 0.2], from: 58, follow: 1, close: 1, up: 22, soft: 6, sky: 0.17, skyC: ['#7089e6', 0.05], rim: 2.6, rimC: '#7f9dff', side: 60, fill: 0.55, fall: 0.8, zen: 0.14, hor: 0.22, warm: 0.05, fog: 0.012, env: 0.14, stars: 0, gain: 1.12 },
    coldnight: { key: 2.3, keyC: ['#ffbd90', 0.15], from: 58, follow: 1, close: 1, up: 18, soft: 4, sky: 0.5, skyC: ['#5f80ea', 0.02], rim: 3.2, rimC: '#86a6ff', side: 58, fill: 0.55, fall: 0.62, zen: 0.4, hor: 0.7, air: ['#2f4fa8', 0.7], warm: 0, fog: 0.02, env: 0.24, stars: 0.8, gain: 1.1 },
    black: { key: 0, keyC: ['#ffd0a0', 0.2], from: 34, up: 50, soft: 5, sky: 0.03, skyC: ['second', 0.6], rim: 0.35, rimC: '#8fb4ff', zen: 0.03, hor: 0.05, warm: 0, fog: 0.03, env: 0.06, stars: 0, gain: 1.1 },
  }
  /** A look as plain numbers, so one can turn into another. */
  function lightNumbers(name, o = {}) {
    const p = { ...(LIGHT[name] || LIGHT.night), ...o }
    const g = col('ground').getHSL({})
    // The world stays dark whatever ground colour was picked: white captions sit on it.
    const base = new T.Color().setHSL(g.h, min(g.s, 0.55), clamp(g.l, 0.08, 0.17))
    const sec = col('second')
    const tint = c => (Array.isArray(c) ? col(c[0]).lerp(c[0] === 'second' ? new T.Color(1, 1, 1) : col('accent'), c[0] === 'second' ? c[1] * 0.4 : c[1]) : col(c))
    const even = c => c.multiplyScalar(1 / max(0.05, max(c.r, c.g, c.b)))
    if (p.air) base.lerp(col(p.air[0]).multiplyScalar(0.5), p.air[1])
    const zen = base.clone().lerp(sec, 0.1).multiplyScalar(p.zen)
    const hor = base.clone().lerp(sec, 0.3).lerp(col('accent'), p.warm * 0.32).multiplyScalar(p.hor)
    const K = even(tint(p.keyC)), S = even(tint(p.skyC)), R = even(tint(p.rimC))
    return { key: p.key, kr: K.r, kg: K.g, kb: K.b, from: p.from, up: p.up, soft: p.soft, sky: p.sky, sr: S.r, sg: S.g, sb: S.b, rim: p.rim, rr: R.r, rg: R.g, rb: R.b, zr: zen.r, zg: zen.g, zb: zen.b, hr: hor.r, hg: hor.g, hb: hor.b, fog: p.fog, env: p.env, stars: p.stars, gain: p.gain, warm: p.warm, side: p.side ?? 34, fill: p.fill ?? 1, fall: p.fall ?? 0, follow: p.follow ?? 0, close: p.close ?? 0 }
  }

  // ---------------------------------------------------------------- values that change over time, readable at any moment
  class Track {
    constructor(v) {
      this.v0 = v
      this.keys = []
    }
    to(v, at, dur, e) {
      const k = { v, at, dur: max(0.001, dur), e: ease(e) }
      this.keys.push(k)
      this.keys.sort((a, b) => a.at - b.at)
      return this
    }
    get(t) {
      let v = this.v0
      for (const k of this.keys) {
        if (t < k.at) break
        v = lerp(v, k.v, k.dur < 0.01 || t >= k.at + k.dur ? 1 : k.e((t - k.at) / k.dur))
      }
      return v
    }
  }
  /** Smooth curve through keys that never swings past them. */
  function curve(ts, vs, d0, d1) {
    const n = ts.length
    if (n === 1) return () => vs[0]
    const h = [], s = [], m = []
    for (let k = 0; k < n - 1; k++) {
      h.push(max(1e-4, ts[k + 1] - ts[k]))
      s.push((vs[k + 1] - vs[k]) / h[k])
    }
    for (let k = 0; k < n; k++) {
      if (k === 0) m.push(d0 ?? 0)
      else if (k === n - 1) m.push(d1 ?? 0)
      else if (s[k - 1] * s[k] <= 0) m.push(0)
      else m.push((3 * (h[k - 1] + h[k])) / ((2 * h[k] + h[k - 1]) / s[k - 1] + (h[k] + 2 * h[k - 1]) / s[k]))
    }
    return t => {
      if (t <= ts[0]) return vs[0] + (t - ts[0]) * m[0]
      if (t >= ts[n - 1]) return vs[n - 1] + (t - ts[n - 1]) * m[n - 1]
      let k = 0
      while (t > ts[k + 1]) k++
      const x = (t - ts[k]) / h[k], x2 = x * x, x3 = x2 * x
      return (2 * x3 - 3 * x2 + 1) * vs[k] + (x3 - 2 * x2 + x) * h[k] * m[k] + (-2 * x3 + 3 * x2) * vs[k + 1] + (x3 - x2) * h[k] * m[k + 1]
    }
  }

  // ---------------------------------------------------------------- where the camera is at every cut, shared by all scenes
  let CUTS = []
  /** Kit.cuts([after scene1, after scene2, ...]): a camera key each, or { cut: true }, or { dip: true } and { dark: true } to change place or time. */
  Kit.cuts = list => {
    CUTS = list || []
  }
  const sceneIds = () => Object.keys(window.YAP_WORDS || {})
  const isView = c => c && c.look !== undefined
  const CHAN = ['yaw', 'pitch', 'roll', 'lens', 'blur']
  const DEF = { yaw: 0, pitch: 8, roll: 0, lens: 54, blur: 1, wide: 3 }
  // How much a camera may do in one second and still feel calm: frame widths, size (as a power of e), degrees round, degrees up or down.
  const CALM = { pan: 0.17, zoom: 0.15, turn: 8, tilt: 4, creep: 0.01 }

  class Stage {
    constructor(id, o = {}) {
      readPalette()
      this.id = id
      this.o = o
      const words = (window.YAP_WORDS || {})[id]
      this.said = Kit.said ? Kit.said(id) : () => 0
      this.length = o.length ?? words?.length ?? 4
      this.nr = max(0, sceneIds().indexOf(id))
      this.scene = new T.Scene()
      this.tl = window.gsap ? window.gsap.timeline({ paused: true }) : null
      this.tracks = new Map()
      this.ticks = []
      this.people = []
      this.goods = new Map()
      this.small = []
      this.mended = []
      this.hurried = []
      this.lamps = []
      this.walls = []
      this.later = []
      this.cam = new T.PerspectiveCamera(48, W / H, 0.05, 900)
      this.keys = []
      this.lights = [{ at: -1, dur: 0.001, v: lightNumbers(o.light || 'night', o.lightWith) }]
      this.shakes = []
      this.dims = new Track(1)
      const sky = new T.Mesh(new T.SphereGeometry(800, 32, 20), (MATS.sky ??= new T.ShaderMaterial({
        side: T.BackSide, depthWrite: false, uniforms: U,
        vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position = p.xyww; }',
        fragmentShader: `varying vec3 vD; ${NOISE} ${AIR} void main(){ vec3 d=normalize(vD); vec3 c=airColor(vec3(d.x,max(d.y,0.),d.z));
          vec3 g=d*105.; vec3 i=floor(g); float r=h31(i); vec3 f=fract(g)-.5; float s=smoothstep(.24,.0,length(f))*step(.988,r)*smoothstep(.03,.3,d.y); c+=vec3(.8,.87,1.)*s*uStars*(.15+.7*fract(r*913.));
          c*=1.+(fbm(d*3.)-.5)*.35; gl_FragColor=vec4(c,1.); }`,
      })))
      sky.frustumCulled = false
      sky.renderOrder = -10
      this.scene.add(sky)
      if (o.floor !== null && o.floor !== false) this.floor(o.floor || 'asphalt')
      stages.push(this)
    }
    /** Seconds in this scene when a word is said. */
    at(word, n) { return this.said(word, n) }
    color(c) { return col(c) }

    // ------------------------------------------------ putting things in
    place(obj, o = {}) {
      const a = o.at ?? [0, 0, 0]
      obj.position.copy(vec(a))
      obj.rotation.order = 'YXZ'
      if (o.turn) obj.rotation.y = o.turn * DEG
      if (o.tip) obj.rotation.x = o.tip * DEG
      if (o.roll) obj.rotation.z = o.roll * DEG
      if (o.size) obj.scale.setScalar(o.size)
      // Flowers in a mug: the mug is still held as a mug.
      if (o.in && o.in !== this.scene) obj.userData.guest = o.in
      ;(o.in || this.scene).add(obj)
      return obj
    }
    /** Puts a Kit.model() (or any three.js object) in the world. */
    add(thing, o = {}) {
      const g = new T.Group()
      g.add(thing instanceof Model ? thing.mesh(o) : thing)
      return this.place(g, o)
    }
    group(o = {}) { return this.place(new T.Group(), o) }

    // ------------------------------------------------ change over time
    /** Moves or changes something: x, y, z, turn, tip, roll (degrees), size, or any number it has (open, power...). */
    to(obj, props, at = 0, dur = 0.8, e = 'power2.inOut') {
      if (!this.tracks.has(obj)) this.tracks.set(obj, {})
      const all = this.tracks.get(obj)
      for (const [k, v] of Object.entries(props)) {
        if (k === 'at') {
          const p = vec(v)
          this.to(obj, { x: p.x, y: p.y, z: p.z }, at, dur, e)
          continue
        }
        if (typeof v !== 'number') continue
        all[k] ??= new Track(read(obj, k))
        all[k].to(v, at, dur, e)
      }
      return this
    }
    /** Starts something off at other values and brings it to where it was placed. */
    from(obj, props, at = 0, dur = 0.8, e = 'power3.out') {
      const back = {}
      for (const k of Object.keys(props)) back[k] = read(obj, k)
      this.to(obj, props, -2, 0.001, 'none')
      return this.to(obj, back, at, dur, e)
    }
    /** Grows out of nothing with a small overshoot. */
    pop(obj, at = 0, dur = 0.55) { return this.from(obj, { size: 0.001 }, at, dur, 'back.out(1.6)') }
    tick(fn) { this.ticks.push(fn) }

    // ------------------------------------------------ light
    light(name, at = 0, dur = 0, o = {}) {
      if (typeof dur === 'object') (o = dur), (dur = 0)
      if (typeof at === 'object') (o = at), (at = 0)
      const prev = this.lights[this.lights.length - 1]
      const v = name ? lightNumbers(name, o) : { ...prev.v, ...o }
      if (at <= 0 && !dur) this.lights = [{ at: -1, dur: 0.001, v }]
      else this.lights.push({ at, dur: max(dur || 1.2, 0.03), v })
      return this
    }
    /** A lamp: with "to" it is a cone of light, without it shines all around. */
    lamp(o = {}) {
      const l = new T.Object3D()
      // Deep yellow light makes faces look painted. Real warm light is much paler than it seems.
      const pale = c => {
        const v = c.getRGB({}, T.SRGBColorSpace), m = max(v.r, v.g, v.b), least = min(v.r, v.g, v.b)
        if (!(v.r === m && v.g > m * 0.62 && least < m * 0.5)) return c
        const k = 0.44 / (1 - least / m)
        return c.setRGB(m - (m - v.r) * k, m - (m - v.g) * k, m - (m - v.b) * k, T.SRGBColorSpace)
      }
      Object.assign(l, { isLamp: true, power: o.power ?? 1, color: pale(col(o.color ?? '#ffc98f').clone()), angle: (o.angle ?? 38) * DEG, reach: o.reach ?? 12, to: o.to ? vec(o.to) : null, weight: o.weight ?? 1 })
      this.lamps.push(l)
      this.place(l, { at: o.at ?? [0, 3, 0], in: o.in })
      if (o.beam && l.to) l.beam = this.beam({ lamp: l, power: typeof o.beam === 'number' ? o.beam : 0.35 })
      return l
    }

    // ------------------------------------------------ camera
    /** keys: { at, look: [x,y,z] or a thing, up, wide, yaw, pitch, lens, roll, blur }. wide = metres across the frame. */
    camera(keys) {
      this.keys = keys
      this.path = null
      return this
    }
    shake(at, amount = 1, dur = 0.5) {
      this.shakes.push({ at, amount, dur })
      return this
    }
    /** Fades everything to dark, or back. */
    dim(v, at, dur = 0.5) {
      this.dims.to(v, at, dur, 'power2.inOut')
      return this
    }
    /**
     * The film is made of shots. In a shot the camera stands nearly still or makes one slow move; for another view there is a
     * clean cut. A move that would have to be faster than an eye likes to follow is made into a cut by itself, and what would
     * only flash by is left out. `this.directed` says so in words.
     */
    buildPath() {
      const full = (k, p) => ({ ...DEF, ...(p || {}), ...k, wide: k.wide ?? p?.wide ?? DEF.wide, cut: !!k.cut })
      const before = CUTS[this.nr - 1], after = CUTS[this.nr], L = this.length
      let keys = this.keys.map(k => ({ at: 0, ...k })).sort((a, b) => a.at - b.at)
      if (isView(before)) keys = [{ ...before, at: 0 }, ...keys.filter(k => k.at > 0.25)]
      if (isView(after)) keys = [...keys.filter(k => k.at < L - 0.25), { ...after, at: L, meets: true }]
      if (!keys.length) keys = [{ at: 0, look: [0, 1, 0], wide: 4 }]
      let prev = null
      keys = keys.map(k => (prev = full(k, prev && { yaw: prev.yaw, pitch: prev.pitch, lens: prev.lens, wide: prev.wide, blur: prev.blur })))
      keys[0].at = 0
      this.directed = []
      const spot = k => vec(k.look).setY(vec(k.look).y + (k.up ?? 0)), far = (a, b) => (a.look === b.look ? 0 : spot(a).distanceTo(spot(b)))
      // Seconds the way from one view to the next needs, so that it feels calm.
      const calmly = (a, b) => max(far(a, b) / ((a.wide + b.wide) / 2) / CALM.pan, abs(log(b.wide / a.wide)) / CALM.zoom, abs(b.yaw - a.yaw) / CALM.turn, abs(b.pitch - a.pitch) / CALM.tilt)
      const other = (a, b) => abs(log(b.wide / a.wide)) > 0.36 || abs(b.yaw - a.yaw) > 24 || far(a, b) / max(a.wide, b.wide) > 0.45
      const shots = [{ from: 0, keys: [keys[0]] }], size = k => `${k.wide.toFixed(1)} m`
      for (let i = 1; i < keys.length; i++) {
        const shot = shots[shots.length - 1], a = shot.keys[shot.keys.length - 1], k = keys[i], gap = k.at - a.at, need = calmly(a, k)
        if (!k.cut && gap >= need && gap > 0.12) { shot.keys.push(k); continue }
        if (!k.cut && !other(a, k)) {
          // Nearly the same view: a cut would only be a jump. They go there slowly, as far as the time allows.
          const u = clamp(gap / max(need, 1e-3)), look = a.look === k.look ? k.look : a.look.isObject3D || k.look.isObject3D ? a.look : spot(a).lerp(spot(k), u).toArray()
          if (gap > 0.3) shot.keys.push({ ...k, look, up: look === a.look ? a.up : look === k.look ? k.up : 0, wide: a.wide * (k.wide / a.wide) ** u, yaw: lerp(a.yaw, k.yaw, u), pitch: lerp(a.pitch, k.pitch, u), lens: lerp(a.lens, k.lens, u), meets: false })
          continue
        }
        const at = k.cut || gap < 0.12 ? k.at : k.at - min(0.5, gap * 0.45)
        // The next scene begins with this view: the cut is there, not a moment before it.
        if (k.meets) { this.directed.push(`the view at the end (${size(k)} wide) cannot be reached calmly from ${size(a)} at ${a.at.toFixed(1)} s, so there is a cut to it where the next scene begins`); continue }
        if (at - shot.from < 1.1 || L - at < 0.9) {
          if (at < 0.35 || (k.cut && at - shot.from < 0.5)) shots[shots.length - 1] = { from: shot.from, keys: [{ ...k, at: shot.from }] }
          this.directed.push(`the view at ${k.at.toFixed(1)} s (${size(k)} wide) would only flash by, it is left out. A shot stands at least 1.1 s; use fewer views`)
          continue
        }
        if (!k.cut) this.directed.push(`from ${a.at.toFixed(1)} to ${k.at.toFixed(1)} s the camera would have to go from ${size(a)} to ${size(k)}${abs(k.yaw - a.yaw) > 20 ? ` and ${abs(k.yaw - a.yaw).toFixed(0)} degrees round` : ''}: too fast (it needs ${need.toFixed(1)} s). There is a cut at ${at.toFixed(1)} s now; write { cut: true } on the word where you want it`)
        if (abs(turnTo(0, (k.yaw - a.yaw) * DEG, 1)) > 2.1) this.directed.push(`the cut at ${at.toFixed(1)} s goes to the other side of the people (${abs(k.yaw - a.yaw).toFixed(0)} degrees), so left and right are swapped. Stay within 110 degrees, or show only one face after it`)
        shots.push({ from: at, keys: [{ ...k, at }] })
      }
      shots.forEach((q, i) => {
        q.to = shots[i + 1]?.from ?? 1e9
        const end = min(q.to, max(L, q.from + 0.5)), z = q.keys[q.keys.length - 1], one = q.keys.length === 1
        // A shot without a move of its own still creeps closer, evenly, without a start or a stop.
        if (one || end - z.at > 1.2) q.keys.push({ ...z, at: end, wide: z.wide * (1 - CALM.creep * min(6, end - z.at)), yaw: z.yaw + CALM.creep * 28 * min(5, end - z.at) })
        q.even = one
        q.ts = q.keys.map(k => k.at)
        this.letPass(q, min(end, L))
        q.fixed = q.keys.every(k => !k.look.isObject3D)
      })
      return (this.path = shots)
    }
    /**
     * Something or somebody who moves goes through a picture that nearly stands still. The camera only comes along by what would
     * leave the picture otherwise, and never fast: for a car it steps back and lets it drive by.
     */
    letPass(q, end) {
      const o = q.keys[0].look
      if (!this.settled || !o?.isObject3D || q.keys.some(k => k.look !== o) || end - q.from < 0.2) return
      let who = o
      while (who && !who.isPerson) who = who.parent
      const own = who && who !== o ? vec(o).sub(who.spotAt(q.from).at) : null, path = []
      for (let k = 0; k <= 8; k++) {
        const t = lerp(q.from, end, k / 8)
        if (who && who.parent === this.scene) path.push(who.spotAt(t).at.clone().add(own ?? new T.Vector3()))
        else {
          for (const g of this.goods.values()) g.goHome()
          for (const [obj, all] of this.tracks) for (const n in all) write(obj, n, all[n].get(t))
          for (const f of this.ticks) f(t)
          this.scene.updateMatrixWorld()
          path.push(vec(o))
        }
      }
      const box = new T.Box3().setFromPoints(path), mid = box.getCenter(new T.Vector3()), h = box.getSize(new T.Vector3()).length() / 2, dur = end - q.from
      let wide = q.keys[0].wide, room = 1
      if (h < 0.05) return
      if ((2 * h) / dur / wide > 0.5) (room = clamp(h / 0.75 / wide, 1, 2.3)), (wide *= room)
      // At most so much of its way that the picture stays calm.
      const k = clamp(min(1 - (0.22 * wide) / h, (0.3 * wide * dur) / (2 * h)))
      if (room > 1) { q.keys = q.keys.map(z => ({ ...z, wide: z.wide * room })); this.directed.push(`at ${q.from.toFixed(1)} s the camera ran after something fast; it stands still now, ${wide.toFixed(1)} m wide, and lets it pass`) }
      q.pass = { mid, k }
    }
    /** The shot that is on at a moment. */
    shotAt(t) {
      const all = this.path || this.buildPath()
      let q = all[0]
      for (const z of all) if (t >= z.from - 1e-6) q = z
      return q
    }
    view(t, shot = this.shotAt(t)) {
      const q = shot, one = (vs, key) => { const d = q.even ? (vs[1] - vs[0]) / (q.ts[1] - q.ts[0]) : 0; return curve(q.ts, vs, d, key === 'last' ? d : q.even ? d : 0) }
      if (!q.P) {
        q.P = {}
        for (const ch of CHAN) q.P[ch] = one(q.keys.map(k => k[ch]))
        q.P.wide = one(q.keys.map(k => log(k.wide)))
      }
      const at_ = () => keys_(q.keys).map((p, i) => { const up = q.keys[i].up ?? 0; return q.pass ? p.setY(p.y - up).sub(q.pass.mid).multiplyScalar(q.pass.k).add(q.pass.mid).setY(p.y + up) : p })
      const f = q.look ?? ['x', 'y', 'z'].map(ch => one(at_().map(p => p[ch])))
      if (q.fixed) q.look = f
      const g = this.global0 + t, P = q.P, wide = exp(P.wide(t))
      const v = { look: new T.Vector3(f[0](t), f[1](t), f[2](t)), wide, yaw: P.yaw(t) + sin(g * 0.37) * 0.22, pitch: P.pitch(t) + sin(g * 0.29 + 1) * 0.12, roll: P.roll(t), lens: P.lens(t), blur: P.blur(t) }
      for (const s of this.shakes) {
        const k = t - s.at
        if (k < 0 || k > s.dur) continue
        const a = s.amount * (1 - k / s.dur) ** 2
        v.look.y += sin(k * 61) * 0.006 * a * wide
        v.look.x += sin(k * 47 + 1) * 0.004 * a * wide
        v.roll += sin(k * 39) * 0.3 * a
      }
      return v
    }
    aim(v, cam) {
      const dist = (v.wide / 2) / (Math.tan((v.lens / 2) * DEG) * (W / H))
      const y = v.yaw * DEG, p = v.pitch * DEG
      cam.position.set(v.look.x + sin(y) * cos(p) * dist, max(0.07, v.look.y + sin(p) * dist), v.look.z + cos(y) * cos(p) * dist)
      cam.up.set(0, 1, 0)
      cam.lookAt(v.look)
      if (v.roll) cam.rotateZ(v.roll * DEG)
      cam.fov = v.lens
      cam.near = max(0.03, dist * 0.02)
      return dist
    }

    // ------------------------------------------------ the state of the world at a moment
    seek(t) {
      // Everything is planned from how the world is at the start, whichever moment is drawn first.
      if (!this.settled && t !== 0) this.seek(0)
      if (this.tl) this.tl.time(clamp(t, 0, this.length + 1), true)
      for (const p of this.people) p.goHome()
      for (const g of this.goods.values()) g.goHome()
      for (const [obj, all] of this.tracks) for (const k in all) write(obj, k, all[k].get(t))
      for (const f of this.ticks) f(t)
      this.scene.updateMatrixWorld()
      if (!this.settled) {
        this.settled = true
        for (const p of this.people) p.findSeats()
        for (const q of this.small) this.setRight(q)
        const when = g => g.when ?? g.steps[0]?.at ?? 0
        const inTurn = [...this.goods.values()].sort((a, b) => when(a) - when(b))
        // The camera is planned here, because it needs to know which way things will go.
        if (this.keys.length) (this.path = null), this.buildPath(), this.shotAt(0)
        this.untangle()
        // What sits in something else moves after it.
        for (const g of inTurn) if (this.hostOf(g)) this.goods.delete(g.g), this.goods.set(g.g, g)
        for (const g of inTurn) g.settle()
        for (const p of this.people) p.toHandles()
        return this.seek(t)
      }
      // First every body, then the things that are held, then the arms that reach for them.
      for (const p of this.people) p.solve(t)
      for (const g of this.goods.values()) g.move(t)
      for (const p of this.people) p.finish(t)
      for (const g of this.goods.values()) if (g.worn && t >= g.worn.at) g.move(t, true)
    }
    /** A map of everything that stands around, seen from above, made once: which triangles lie over which 20 cm of ground. */
    mapOut() {
      const M = (this.map = { size: 0.2, cells: new Map(), tri: [], owner: [], solids: [] })
      // Only where people go. The mountains can wait.
      const spots = this.people.flatMap(p => [p.getWorldPosition(new T.Vector3()), ...p.moves.filter(m => m.to).map(m => m.to)])
      const near = (x0, x1, z0, z1) => spots.some(p => x1 > p.x - 9 && x0 < p.x + 9 && z1 > p.z - 9 && z0 < p.z + 9)
      const a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), ball = new T.Sphere()
      const take = o => {
        const g = o.geometry, P = g.attributes.position, I = g.index, n = I ? I.count : P.count
        g.boundingSphere ?? g.computeBoundingSphere()
        ball.copy(g.boundingSphere).applyMatrix4(o.matrixWorld)
        if (!near(ball.center.x - ball.radius, ball.center.x + ball.radius, ball.center.z - ball.radius, ball.center.z + ball.radius)) return
        const id = M.solids.push(o) - 1
        for (let i = 0; i < n; i += 3) {
          a.fromBufferAttribute(P, I ? I.getX(i) : i).applyMatrix4(o.matrixWorld)
          b.fromBufferAttribute(P, I ? I.getX(i + 1) : i + 1).applyMatrix4(o.matrixWorld)
          c.fromBufferAttribute(P, I ? I.getX(i + 2) : i + 2).applyMatrix4(o.matrixWorld)
          const area = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z)
          if (abs(area) < 1e-9) continue
          const x0 = min(a.x, b.x, c.x), x1 = max(a.x, b.x, c.x), z0 = min(a.z, b.z, c.z), z1 = max(a.z, b.z, c.z)
          if (!near(x0, x1, z0, z1)) continue
          const k = M.owner.push(id) - 1
          M.tri.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z)
          for (let q = floor(max(x0, -60) / M.size); q <= floor(min(x1, 60) / M.size); q++) for (let r = floor(max(z0, -60) / M.size); r <= floor(min(z1, 60) / M.size); r++) {
            const key = q * 4096 + r, list = M.cells.get(key)
            list ? list.push(k) : M.cells.set(key, [k])
          }
        }
      }
      const walk = o => {
        if (o.isPerson || this.goods.has(o) || o.isLamp || o.userData.airy || !o.visible) return
        if (o.isMesh && !o.isInstancedMesh && o.castShadow && o.geometry?.attributes.position && !o.material.transparent) take(o)
        for (const q of o.children) walk(q)
      }
      walk(this.scene)
      return M
    }
    /** The height of what stands or lies at a spot, between two heights. null when there is nothing. */
    topAt(x, z, from = 3, to = 0, but = null) {
      const M = this.map ?? this.mapOut(), list = M.cells.get(floor(x / M.size) * 4096 + floor(z / M.size))
      if (!list) return null
      let best = null
      for (const k of list) {
        const i = k * 9, t = M.tri, ax = t[i], az = t[i + 2], bx = t[i + 3] - ax, bz = t[i + 5] - az, cx = t[i + 6] - ax, cz = t[i + 8] - az
        const d = bx * cz - cx * bz, px = x - ax, pz = z - az, u = (px * cz - cx * pz) / d, v = (bx * pz - px * bz) / d
        if (u < -1e-6 || v < -1e-6 || u + v > 1.000001) continue
        const y = t[i + 1] + u * (t[i + 4] - t[i + 1]) + v * (t[i + 7] - t[i + 1])
        if (y > from || y < to || (best !== null && y <= best)) continue
        if (but) { let o = M.solids[M.owner[k]]; while (o && o !== but) o = o.parent; if (o) continue }
        best = y
      }
      return best
    }
    /** The same as topAt, but gaps between slats and cushions do not count. */
    /** The thing whose top is at a spot: the whole chair, not its cushion. */
    whatAt(x, z, y) {
      const M = this.map ?? this.mapOut()
      for (const [a, b] of [[0, 0], [0.03, 0], [-0.03, 0], [0, 0.03], [0, -0.03]]) for (const k of M.cells.get(floor((x + a) / M.size) * 4096 + floor((z + b) / M.size)) ?? []) {
        const i = k * 9, t = M.tri
        if (abs((t[i + 1] + t[i + 4] + t[i + 7]) / 3 - y) > 0.05) continue
        let o = M.solids[M.owner[k]]
        while (o.parent && o.parent !== this.scene) o = o.parent
        return o
      }
      return null
    }
    /** Is there something with a surface at a spot: a table, a box, a step? Flowers and stalks are not in the way of a knee. */
    boardAt(x, z, from, to, but = null) {
      const y = this.topAt(x, z, from, to, but)
      return y !== null && [[0.09, 0], [-0.09, 0], [0, 0.09], [0, -0.09]].filter(([a, b]) => { const h = this.topAt(x + a, z + b, from, to, but); return h !== null && abs(h - y) < 0.05 }).length > 1
    }
    topNear(x, z, from, to, but = null, r = 0.02) {
      let best = null
      for (const [a, b] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) { const h = this.topAt(x + a, z + b, from, to, but); if (h !== null && (best === null || h > best)) best = h }
      return best
    }
    /** Doors and other things that move by themselves, as meshes that stand where they are at a moment. */
    movedAt(t) {
      const all = []
      for (const [obj, keys] of this.tracks) {
        if (!obj.isObject3D || obj.isPerson || obj.isLamp || this.goods.has(obj)) continue
        for (const k in keys) write(obj, k, keys[k].get(t))
        obj.updateWorldMatrix(true, true)
        // Copies, because the world goes back to its beginning.
        obj.traverseVisible(o => { if (o.isMesh && !o.isInstancedMesh && o.castShadow && !o.material.transparent) { const c = new T.Mesh(o.geometry, new T.MeshBasicMaterial({ side: T.DoubleSide })); c.matrixAutoUpdate = false; c.matrixWorld.copy(o.matrixWorld); all.push(c) } })
        for (const k in keys) write(obj, k, keys[k].get(0))
        obj.updateWorldMatrix(true, true)
      }
      return all
    }
    /** How high the underside of something this wide has to be at a spot, with a slope that begins before every edge. */
    clearOf(x, y, z, wide = 0, but = null, cap = 9) {
      const top = (a, d) => this.topAt(x + sin(a) * d, z + cos(a) * d, min(y + 0.45, max(cap, y + 0.01)), y - 0.05, but)
      let best = top(0, 0)
      for (let k = 0; k < 12; k++) {
        const a = (k / 12) * PI * 2
        for (let d = 0.05; d < wide + 0.26; d += 0.05) {
          let h = top(a, d)
          if (h === null) continue
          let lo = d - 0.05, hi = d
          for (let n = 0; n < 6; n++) { const m = (lo + hi) / 2, q = top(a, m); q === null ? (lo = m) : ((hi = m), (h = q)) }
          best = max(best ?? -1e9, h - max(0, hi - wide) * 1.9)
          break
        }
      }
      return best
    }
    /** Where a held thing is at a moment, before anything about hands is worked out. */
    placeOf(good, t) { return this.poseOf(good, t).p }
    /** What a thing is part of, when that is held itself: a flower in a bunch. */
    hostOf(good) {
      for (let o = good.g.parent; o && o !== this.scene; o = o.parent) if (this.goods.has(o)) return this.goods.get(o)
      return null
    }
    poseOf(good, t) {
      let P = good.restAt(t)
      const host = this.hostOf(good)
      if (this.settled && host?.steps.length && t >= host.steps[0].at) {
        // It is where the other one is held at that moment, not where that stood in the beginning.
        host.settle()
        for (const p of this.people) p.goHome(), p.solve(t)
        host.now = host.poseAt(t, host.restAt(t))
        host.place()
        good.goHome()
        P = good.rest()
        host.goHome()
        host.g.updateMatrixWorld(true)
      }
      for (const s of good.steps) if (s.at + s.dur <= t && (s.kind === 'put' || s.kind === 'lay')) P = s.pose(t)
      return P
    }
    lightAt(t) {
      let v = this.lights[0].v
      for (const k of this.lights) {
        if (t < k.at) break
        const x = smooth(k.at, k.at + k.dur, t)
        if (x >= 1) v = k.v
        else if (k.at > -1) {
          const a = v
          v = {}
          for (const n in k.v) v[n] = lerp(a[n], k.v[n], x)
          // The sun never wanders across the sky: its glow goes out on one side and comes up on the other.
          const b = k.v, wide = min(1, abs(a.from - b.from) / 40)
          v.sunAt = x < 0.5 ? [a.from, a.up] : [b.from, b.up]
          v.glow = lerp(1, abs(1 - 2 * x), wide)
        }
      }
      // Where people are, it is never so dark that nobody sees their faces.
      return this.people.length && v.key < 0.6 ? { ...v, key: max(v.key, 0.6), sky: max(v.sky, 0.24), env: max(v.env, 0.2) } : v
    }
    /** Big things step aside when they would stand between the camera and what it looks at. */
    wall(obj, inside = false) {
      this.walls.push({ obj, inside, box: null })
      return obj
    }
    clearView(t) {
      if (!this.walls.length) return
      const v = this.view(t)
      const cam = this.eye(v)
      const ray = new T.Ray(), inv = new T.Matrix4(), hit = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3()
      this.scene.updateMatrixWorld()
      for (const w of this.walls) {
        w.box ??= boxOf(w.obj)
        inv.copy(w.obj.matrixWorld).invert()
        a.copy(cam).applyMatrix4(inv)
        b.copy(v.look).applyMatrix4(inv)
        const near = w.box.distanceToPoint(a) < (w.inside ? 0.05 : 0.35)
        let cross = false
        if (!w.inside && !near) {
          const l = a.distanceTo(b)
          ray.origin.copy(a)
          ray.direction.copy(b).sub(a).normalize()
          const h = ray.intersectBox(w.box, hit)
          cross = !!h && h.distanceTo(a) < l * 0.86 && !w.box.containsPoint(b)
        }
        w.obj.visible = !(near || cross)
        if (w.obj.userData.noShadow) w.obj.castShadow = false
      }
    }
    eye(v) {
      const dist = (v.wide / 2) / (Math.tan((v.lens / 2) * DEG) * (W / H))
      const y = v.yaw * DEG, p = v.pitch * DEG
      return new T.Vector3(v.look.x + sin(y) * cos(p) * dist, max(0.07, v.look.y + sin(p) * dist), v.look.z + cos(y) * cos(p) * dist)
    }
    /** Small things that hang in the air next to a table or a little above it are put on it. */
    setRight({ g, what, o }) {
      if (g.userData.guest || g.parent !== this.scene || g.scale.x > 1.4 || this.tracks.has(g)) return
      const good = this.goods.get(g)
      if (good?.grabs.some(k => k.at <= 0)) return
      const b = boxOf(g).applyMatrix4(g.matrixWorld)
      if (b.isEmpty()) return
      const x = (b.min.x + b.max.x) / 2, z = (b.min.z + b.max.z) / 2, y = b.min.y
      const gap = y - (this.topNear(x, z, y + 0.2, 0, g) ?? 0)
      if (abs(gap) < (what === 'phone' ? 0.12 : 0.06) && ['phone', 'keyring', 'letter', 'card'].includes(what) && o.tip === undefined && !o.stand && b.max.y - b.min.y > 0.05) {
        // Nobody stands a phone or keys on end: it lies on its back.
        g.rotation.order = 'YXZ'
        g.rotation.x = -PI / 2
        g.updateMatrixWorld(true)
        g.position.y += y - gap + 0.001 - boxOf(g).applyMatrix4(g.matrixWorld).min.y
        if (good) good.home.p.copy(g.position), good.home.r.copy(g.rotation)
        return
      }
      if (abs(gap) < 0.025) return
      const at = `[${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)}]`
      let to = null
      if (gap > 0) for (let r = 0.08; r <= 0.5 && !to; r += 0.07) for (let k = 0; k < 16 && !to; k++) {
        const a = (k / 16) * PI * 2, q = r + 0.09
        const near = this.topNear(x + sin(a) * r, z + cos(a) * r, y + 0.12, y - 0.12, g), further = this.topNear(x + sin(a) * q, z + cos(a) * q, y + 0.12, y - 0.12, g)
        if (near !== null && further !== null && y > 0.12) to = [sin(a) * q, further - y, cos(a) * q]
      }
      if (!to && abs(gap) < 0.25) to = [0, -gap, 0]
      if (!to) return void (y > 0.3 && this.mended.push(`the ${what} at ${at} hangs in the air, ${gap.toFixed(2)} m above what is under it. Put it on something, unless it is meant as a sign.`))
      g.position.x += to[0]
      g.position.y += to[1]
      g.position.z += to[2]
      if (good) good.home.p.copy(g.position)
      this.mended.push(`the ${what} at ${at} ${gap > 0 ? 'hung in the air' : 'was sunk into something'}. It has been moved to [${g.position.toArray().map(v => v.toFixed(2)).join(', ')}]; use that place in every scene.`)
    }
    /** A hand that is needed for something else first gives what it holds to the other hand. Nothing stays behind in the air. */
    untangle() {
      // Which hand is nearer is only known now: a walk, a turn or a seat may have come after the line that takes the thing.
      for (const g of this.goods.values()) for (const k of g.grabs) if (k.nearer && !g.grabs.some(q => q.way === 'also' && q.from?.includes(k))) {
        const s = k.nearer()
        if (s !== k.s && ![...this.goods.values()].some(q => q !== g && q.grabs.some(z => z.who === k.who && z.s === s && z.at < k.until && z.until > k.at - 0.4))) k.s = s
      }
      const all = [...this.goods.values()].flatMap(g => g.grabs.map(k => ({ g, k }))).sort((a, b) => a.k.at - b.k.at)
      for (const { g, k } of [...all]) {
        if (k.way !== 'take' && k.way !== 'meet') continue
        // Two who meet first find the way to each other, and the hands that are closest and free.
        if (g.before) g.before(), (g.before = null)
        const from = k.at - (k.dur ?? 0.7) * 0.85
        for (const side of k.both ? ['L', 'R'] : [k.s]) {
          const clash = all.find(q => q.g !== g && q.k.who === k.who && q.k.s === side && q.k.way !== 'also' && q.k.at < k.at && q.k.until > from + 0.05)
          if (!clash) continue
          const other = side === 'L' ? 'R' : 'L', full = k.both || clash.k.both || clash.g.how?.kind === 'hands' || all.some(q => q.g !== clash.g && q.k !== k && q.k.who === k.who && q.k.s === other && q.k.at < k.until && q.k.until > from)
          if (full) this.hurried.push(`at ${max(0, k.at).toFixed(1)} s the person in ${k.who.o.top ?? 'accent'} needs a hand that is full. Let them put something down before, or leave it out.`)
          else all.push({ g: clash.g, k: k.who.change(clash.g, clash.k, other, from - 0.14) })
        }
      }
    }
    /** Goes through the scene and measures what an eye would stumble over. Sentences, with the second it happens. */
    faults() {
      this.global0 ??= 0
      const seen = new Map(), step = 0.15
      const say = (t, key, text) => { const q = seen.get(key) ?? { from: t, n: 0, text }; q.n++; q.to = t; if (!seen.has(key)) seen.set(key, q) }
      this.seek(0)
      const who = p => `the person in ${p.o.top ?? 'accent'} (number ${this.people.indexOf(p) + 1})`
      const name = g => this.small.find(q => q.g === g)?.what ?? 'thing'
      for (let t = 0; t <= this.length; t += step) {
        this.seek(t)
        for (const p of this.people) {
          const me = p.spotAt(t), stands = !me.sits && me.rise > -0.2 && !p.num.lay.get(t) && !p.parent?.rise
          if (stands) {
            const top = this.topAt(me.at.x, me.at.z, me.at.y + 1.1 * me.s, me.at.y + 0.2 * me.s, p.pulled)
            if (top !== null) say(t, `in${this.people.indexOf(p)}`, `${who(p)} stands inside something ${(top - me.at.y).toFixed(2)} m high, at [${me.at.x.toFixed(2)}, ${me.at.z.toFixed(2)}]. Move them.`)
          }
          for (const q of this.people) if (q !== p && this.people.indexOf(q) > this.people.indexOf(p)) {
            const b = q.spotAt(t)
            if (hypot(me.at.x - b.at.x, me.at.z - b.at.z) < 0.34 * (me.s + b.s) / 2 && abs(me.at.y - b.at.y) < 0.5) say(t, `two${this.people.indexOf(p)}${this.people.indexOf(q)}`, `${who(p)} and ${who(q)} stand inside each other.`)
          }
          // Somebody's hand in the head of somebody else (or in their own).
          for (const q of this.people) p.hands.forEach((h, k) => {
            h.updateWorldMatrix(true, false)
            q.head.updateWorldMatrix(true, false)
            for (const y of [0.05, 0.09]) {
              const v = q.head.worldToLocal(h.localToWorld(new T.Vector3(0, y, 0)))
              if (hypot(v.x / 0.1, (v.y + 0.01) / 0.12, v.z / 0.105) < 0.9) return say(t, `head${this.people.indexOf(p)}${this.people.indexOf(q)}${k}`, `the ${k ? 'right' : 'left'} hand of ${who(p)} goes into ${p === q ? 'their own head' : `the head of ${who(q)}`}. ${p === q ? 'Bring it lower or further out.' : 'A flower goes into the hair with a.tuck(flower, b, t); anything else is given with a.give(thing, b, t).'}`)
            }
          })
          p.hands.forEach((h, k) => { if (h.userData.bent > 66) say(t, `bent${this.people.indexOf(p)}${k}`, `the ${k ? 'right' : 'left'} wrist of ${who(p)} is bent ${h.userData.bent.toFixed(0)} degrees.`) })
        }
        if (this.keys.length) {
          // Somebody's back right in front of the camera.
          const v = this.view(t), eye = this.eye(v), far = hypot(v.look.x - eye.x, v.look.z - eye.z)
          for (const p of this.people) {
            if (p.parent !== this.scene) continue
            const b = p.spotAt(t), at = b.at.clone().addScaledVector(b.ahead, b.fore * b.s), u = ((at.x - eye.x) * (v.look.x - eye.x) + (at.z - eye.z) * (v.look.z - eye.z)) / (far * far || 1)
            if (u > 0.02 && u * far < far - 0.45 && b.at.y + (1.7 + b.rise) * b.s > lerp(eye.y, v.look.y, u) && nearest(eye, v.look, at) < 0.2 * b.s) say(t, `back${this.people.indexOf(p)}`, `${who(p)} stands between the camera and what it looks at. Move the camera to the other side, or let them stand elsewhere.`)
          }
        }
        for (const g of this.goods.values()) {
          const mine = g.grabs.filter(k => k.way !== 'meet')
          if (g.worn && t >= g.worn.at - 0.1) continue
          if (!mine.length || t < mine[0].at || mine.some(k => t > k.at - 0.05 && t < k.until + 0.3)) continue
          const b = boxOf(g.g).applyMatrix4(g.g.matrixWorld), y = b.min.y, under = this.topNear((b.min.x + b.max.x) / 2, (b.min.z + b.max.z) / 2, y + 0.05, y - 0.04)
          if (under === null && y > 0.04) say(t, `air${name(g.g)}`, `the ${name(g.g)} hangs in the air, no hand is on it and nothing is under it.`)
        }
        for (const g of this.goods.values()) for (const k of g.grabs) {
          if (k.short > 0.03) say(t, `short${name(g.g)}${this.people.indexOf(k.who)}`, `the hand of ${who(k.who)} does not reach the ${name(g.g)}: ${(k.short * 100).toFixed(0)} cm are missing. Let them stand closer and in front of it.`)
        }
      }
      for (const p of this.people) for (const t of p.nowhere ?? []) seen.set(`sit${this.people.indexOf(p)}${t}`, { n: 9, from: max(0, t), text: `${who(p)} sits on nothing: there is no seat at that spot. Put a chair, bench or sofa at the same "at".` })
      for (const g of this.goods.values()) for (const k of g.grabs) if (k.deal?.plan && k.s === k.deal.hands[0]) {
        if (k.deal.plan.wall) seen.set(`wall${name(g.g)}`, { n: 9, from: k.at, text: `something solid stands between the two who hand over the ${name(g.g)} (an open door, a wall, a shelf). Let the door open the other way, or put them on the same side of it.` })
        else if (k.deal.plan.cost > 4) seen.set(`deal${name(g.g)}`, { n: 9, from: k.at, text: `handing over the ${name(g.g)} is awkward from where they are. Put them face to face, 0.95 to 1.1 m apart, with nothing between them.` })
      }
      if (this.keys.length) this.shotAt(0)
      return [...this.mended.map(m => `- ${m}`), ...(this.directed ?? []).map(m => `- camera: ${m}.`), ...[...new Set(this.hurried)].map(m => `- ${m}`), ...[...seen.values()].filter(q => q.n > 1).map(q => `- at ${q.from.toFixed(1)} s: ${q.text}`)]
    }
    end() {
      if (window.YAP_TRY) return (this.global0 = 0), null
      const tl = window.gsap.timeline({ paused: true })
      tl.to({ t: 0 }, { t: 1, duration: this.length, ease: 'none' }, 0)
      const all = [...document.querySelectorAll(`[data-composition-id="${this.id}"]`)]
      const host = all[all.length - 1] || document.body
      const root = host.querySelector('#root') || [...host.children].find(e => e.tagName === 'DIV') || host
      const c = document.createElement('canvas')
      c.width = W
      c.height = H
      c.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0'
      c.setAttribute('data-layout-ignore', '')
      root.prepend(c)
      this.out = c.getContext('2d', { alpha: false })
      const timed = all.find(e => e.hasAttribute('data-start')) || document.getElementById(this.id)
      this.start = Number(timed?.getAttribute('data-start') || 0)
      this.global0 = this.start
      if (this.later.length) {
        // Where the camera goes, for things that must keep out of its way.
        this.seek(0)
        const path = []
        for (let k = 0; k <= 30; k++) {
          const v = this.view((k / 30) * this.length)
          path.push([this.eye(v), v.look])
        }
        for (const f of this.later) f(path)
      }
      if (lastTime !== null) onSeek(lastTime)
      return tl
    }
  }
  /** The size of a thing in its own space, without its lamps and light cones. */
  /** Every shape that belongs to a thing, without what was put into it later. */
  function shapes(obj, f) {
    const go = o => {
      if (o !== obj && o.userData.guest === obj && !o.userData.own) return
      f(o)
      for (const c of o.children) go(c)
    }
    go(obj)
  }
  function boxOf(obj, own = false) {
    obj.updateWorldMatrix(true, true)
    const inv = obj.matrixWorld.clone().invert()
    const box = new T.Box3()
    const add = m => {
      if (!m.isMesh || !m.castShadow) return
      m.geometry.computeBoundingBox()
      box.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld.clone().premultiply(inv)))
    }
    own ? shapes(obj, add) : obj.traverse(add)
    return box
  }
  const keys_ = keys => keys.map(k => vec(k.look).add(new T.Vector3(0, k.up ?? 0, 0)))
  const MAP = { x: ['position', 'x', 1], y: ['position', 'y', 1], z: ['position', 'z', 1], turn: ['rotation', 'y', DEG], tip: ['rotation', 'x', DEG], roll: ['rotation', 'z', DEG] }
  function read(o, k) {
    const m = o.isObject3D && MAP[k]
    if (m) return o[m[0]][m[1]] / m[2]
    if (k === 'size' && o.isObject3D) return o.scale.x
    return Number(o[k] ?? 0)
  }
  function write(o, k, v) {
    const m = o.isObject3D && MAP[k]
    if (m) o[m[0]][m[1]] = v * m[2]
    else if (k === 'size' && o.isObject3D) o.scale.setScalar(max(1e-4, v))
    else o[k] = v
  }

  // ---------------------------------------------------------------- drawing one frame
  const stages = []
  let lastTime = null
  let warm = false
  /** How many moments make one frame. A computer without a graphics card gets by with four. */
  const QUALITY = Number(new URLSearchParams(location.search).get('q')) || window.YAP_3D_SAMPLES || 0

  function draw(st, t) {
    const g = gpu()
    const r = g.r
    const shutter = 0.5 / FPS
    // Fast camera moves need more moments per frame, or the blur falls apart into ghosts.
    const shot = st.shotAt(t), inShot = x => clamp(x, shot.from, shot.to - 1e-4)
    const a = st.view(inShot(t - shutter / 2), shot), b = st.view(inShot(t + shutter / 2), shot)
    const px = (Math.abs(a.yaw - b.yaw) / (a.lens * W / H)) * W * 0.8 + (abs(a.pitch - b.pitch) / a.lens) * H + (a.look.distanceTo(b.look) / a.wide) * W + abs(log(a.wide / b.wide)) * W * 0.5
    const N = g.slow ? QUALITY || 4 : min(56, max(QUALITY || 12, ceil(px / 6)))
    if (!g.rig.parent || g.rig.parent !== st.scene) st.scene.add(g.rig)
    st.scene.environment = g.env
    const cam = st.cam
    const jitter = st.nr * 7
    r.setRenderTarget(g.sum)
    r.setClearColor(0, 1)
    r.clear()
    g.add.uniforms.a.value = g.main.texture
    g.add.uniforms.k.value = 1 / N
    g.add.uniforms.d.value = g.main.depthTexture
    let L
    st.seek(t)
    st.clearView(t)
    for (let s = 0; s < N; s++) {
      const ts = inShot(t + shutter * ((s + 0.5) / N - 0.5))
      st.seek(ts)
      L = st.lightAt(ts)
      const v = st.view(ts, shot)
      const dist = st.aim(v, cam)
      // The lens: a small round opening. What is as far as the subject stays sharp.
      const q1 = halton(s, 2), q2 = halton(s, 3)
      const soft = st.land_ ? min(1, (1.6 / v.wide) ** 1.7) : 1
      const ra = sqrt((s + 0.5) / N) * v.blur * 0.008 * v.wide * soft, an = s * 2.39996 + jitter
      const focus = new T.Vector3(0, 0, -dist).applyMatrix4(cam.matrix.compose(cam.position, cam.quaternion, cam.scale))
      const right = new T.Vector3(1, 0, 0).applyQuaternion(cam.quaternion), upv = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion)
      const roll = cam.quaternion.clone()
      cam.position.addScaledVector(right, cos(an) * ra).addScaledVector(upv, sin(an) * ra)
      cam.position.y = max(0.06, cam.position.y)
      const m = new T.Matrix4().lookAt(cam.position, focus, new T.Vector3(0, 1, 0).applyQuaternion(roll))
      cam.quaternion.setFromRotationMatrix(m)
      cam.setViewOffset(W, H, q1 - 0.5, 960 - EYE_Y + q2 - 0.5, W, H)
      cam.updateMatrixWorld()
      lights(g, st, L, v, s, N, cam, ts)
      st.scene.environmentIntensity = L.env
      U.uTime.value = ts + st.global0
      r.shadowMap.autoUpdate = true
      if (st.mirror) reflect(g, st, cam)
      else U.uReflOn.value = 0
      r.setRenderTarget(g.main)
      r.clear()
      r.render(st.scene, cam)
      r.shadowMap.autoUpdate = true
      g.add.uniforms.lens.value.set(cam.near, cam.far, dist, (9.5 * v.blur * soft) / sqrt(N))
      g.blit(g.add, g.sum)
    }
    // Light that spills over in the lens, then the film look.
    g.back.uniforms.a.value = g.sum.texture
    g.blit(g.back, g.main)
    let src = g.main
    g.bloom.forEach((b, k) => {
      g.down.uniforms.a.value = src.texture
      g.down.uniforms.px.value.set(1 / src.width, 1 / src.height)
      g.down.uniforms.first.value = k === 0 ? 1 : 0
      g.blit(g.down, b)
      src = b
    })
    let top = g.bloom[g.bloom.length - 1]
    for (let k = g.bloom.length - 2; k >= 0; k--) {
      g.grow.uniforms.a.value = top.texture
      g.grow.uniforms.b.value = g.bloom[k].texture
      g.grow.uniforms.px.value.set(1 / top.width, 1 / top.height)
      g.blit(g.grow, g.up[k])
      top = g.up[k]
    }
    const f = g.final.uniforms
    f.a.value = g.main.texture
    f.b.value = top.texture
    f.gain.value = L.gain
    f.frame.value = Math.round((st.global0 + t) * FPS) % 97
    let dim = st.dims.get(t)
    const cutDark = c => c?.dark
    // A jump in time or to another place: the light dips for three pictures, so that the cut looks meant.
    const place = c => c?.dip || c?.whip
    if (place(CUTS[st.nr])) dim *= lerp(0.5, 1, smooth(0, 0.12, st.length - t))
    if (place(CUTS[st.nr - 1])) dim *= lerp(0.5, 1, smooth(0, 0.16, t))
    if (cutDark(CUTS[st.nr])) dim *= lerp(0.06, 1, smooth(0, 0.26, st.length - t))
    if (cutDark(CUTS[st.nr - 1])) dim *= lerp(0.06, 1, smooth(0, 0.34, t))
    f.dim.value = dim
    const sh = col('second').lerp(new T.Color(1, 1, 1), 0.72), li = col('accent').lerp(new T.Color(1, 1, 1), 0.9)
    const ev = c => 1 / max(0.01, 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b)
    f.shadowTint.value.set(sh.r, sh.g, sh.b).multiplyScalar(ev(sh))
    f.lightTint.value.set(li.r, li.g, li.b).multiplyScalar(ev(li))
    g.blit(g.final, null)
    st.out.drawImage(g.canvas, 0, 0)
  }

  const tmp = new T.Vector3()
  function lights(g, st, L, v, s, N, cam, t) {
    if (L.follow) L = { ...L, from: L.from + L.follow * (st.yaw0 ??= st.view(0).yaw) }
    U.uFall.value.set(v.look.x, v.look.y, v.look.z, clamp(v.wide, 0.9, 7))
    U.uFallK.value = L.fall
    const dir = (from, up) => new T.Vector3(sin(from * DEG) * cos(up * DEG), sin(up * DEG), cos(from * DEG) * cos(up * DEG))
    const R = clamp(v.wide * 1.75, 2.2, 46)
    const mid = v.look.clone().addScaledVector(tmp.set(-sin(v.yaw * DEG), 0, -cos(v.yaw * DEG)), R * 0.25)
    // close: the lamp stands in the room, so walls further away than that throw no shadow on the subject.
    const sun = (l, d, bias, close = 0) => {
      const near = close ? max(R * 0.2, R * 3 - close) : R * 0.2
      l.target.position.copy(mid)
      l.position.copy(mid).addScaledVector(d, R * 3)
      const c = l.shadow.camera
      if (c.right !== R || c.near !== near) {
        c.left = c.bottom = -R
        c.right = c.top = R
        c.near = near
        c.far = R * 6.5
        c.updateProjectionMatrix()
      }
      l.shadow.normalBias = ((R * 2) / l.shadow.mapSize.x) * bias
      l.shadow.bias = -0.0004
      l.updateMatrixWorld()
      l.target.updateMatrixWorld()
    }
    // The main lamp has a size, so shadows start sharp and get softer.
    const i = (s * 7 + 3) % N
    const ra = sqrt((i + 0.5) / N) * L.soft, an = i * 2.39996 + 1
    sun(g.key, dir(L.from + ra * cos(an), L.up + ra * sin(an)), 1.6, L.close > 0.01 ? 1.5 / L.close : 0)
    g.key.color.setRGB(L.kr, L.kg, L.kb)
    g.key.intensity = L.key
    // The sky: a different piece of it each time, so corners and undersides darken by themselves.
    const j = (s * 5 + 1) % N
    const el = Math.asin(clamp(1 - ((j + 0.5) / N) * 0.86)) / DEG
    sun(g.sky, dir(j * 137.508 + 20, max(14, el)), 2.4)
    g.sky.color.setRGB(L.sr, L.sg, L.sb)
    g.sky.intensity = L.sky * 1.5
    // The rim stands behind whatever the camera looks at.
    const rd = dir(v.yaw + 180 - L.side, 26)
    g.rim.target.position.copy(v.look)
    g.rim.position.copy(v.look).addScaledVector(rd, 20)
    g.rim.color.setRGB(L.rr, L.rg, L.rb)
    g.rim.intensity = L.rim * 0.62
    g.fill.target.position.copy(v.look)
    g.fill.position.copy(v.look).addScaledVector(dir(v.yaw - 24, 20), 20)
    g.fill.color.setRGB((L.kr + 1) / 2, (L.kg + 1) / 2, (L.kb + 1) / 2)
    g.fill.intensity = L.key > 0.01 ? (0.34 + 0.05 * L.key) * L.fill : 0
    g.hemi.color.setRGB(L.sr, L.sg, L.sb)
    g.hemi.groundColor.setRGB(L.kr, L.kg, L.kb).multiplyScalar(0.3)
    g.hemi.intensity = L.sky * 0.28
    U.uHor.value.setRGB(L.hr, L.hg, L.hb)
    U.uZen.value.setRGB(L.zr, L.zg, L.zb)
    if (st.land_) st.openSky(L)
    const [sunF, sunU] = L.sunAt ?? [L.from, L.up]
    U.uSunDir.value.copy(cos(sunF * DEG) < 0 ? dir(sunF, sunU) : dir(sunF + 180, max(4, sunU * 0.35)))
    U.uSunCol.value.setRGB(L.kr, L.kg, L.kb).multiplyScalar(L.key * L.warm * 0.35 * (L.glow ?? 1))
    U.uFog.value.set(L.fog * (st.haze ?? 1), 0.18, st.fog?.amount ?? 0, 1 / (st.fog?.h ?? 2))
    U.uStars.value = L.stars
    U.uSheen.value.setRGB(L.rr, L.rg, L.rb).multiplyScalar(L.rim * 0.16 + L.sky * 0.12)
    U.uJit.value.set(halton(s, 5) - 0.5, halton(s, 7) - 0.5, s / N)
    // Lamps in the world: the few that matter most from here.
    const faces = st.people.map(p => p.frame?.eye).filter(Boolean)
    const list = st.lamps.filter(l => l.power > 0.001 && shown(l)).map(l => {
      const p = l.getWorldPosition(new T.Vector3())
      const near_ = min(9, ...faces.map(q => q.distanceTo(p)))
      const d = p.distanceTo(v.look)
      return { l, p, dim: lerp(0.26, 1, smooth(0.3, 1.5, near_)), w: (l.power * l.weight) / (1 + (d / (l.reach * 0.6)) ** 2), fade: smooth(l.reach * 6, l.reach * 3, d) }
    }).sort((a, b) => b.w - a.w)
    const cones = list.filter(x => x.l.to), balls = list.filter(x => !x.l.to)
    g.spots.forEach((S, k) => {
      const x = cones[k]
      if (!x) return void (S.intensity = 0)
      const l = x.l
      S.position.copy(x.p)
      const j2 = (s * 3 + k) % N, q = sqrt((j2 + 0.5) / N) * 0.07, aa = j2 * 2.39996
      S.position.x += cos(aa) * q
      S.position.z += sin(aa) * q
      const local = l.to.clone()
      if (l.parent && l.parent !== st.scene) l.parent.localToWorld(local)
      S.target.position.copy(local)
      S.color.copy(l.color)
      // A lamp that is about to lose its place to a stronger one fades instead of blinking off.
      const rival = cones[g.spots.length]?.w ?? 0
      S.intensity = clamp((x.w - rival) / (x.w * 0.2 + 1e-6)) * l.power * 2.3 * max(0.35, x.p.distanceTo(local)) ** 1.7 * x.fade
      S.angle = l.angle
      S.distance = l.reach * 2.2
      S.updateMatrixWorld()
      S.target.updateMatrixWorld()
    })
    g.points.forEach((P, k) => {
      const x = balls[k]
      if (!x) return void (P.intensity = 0)
      P.position.copy(x.p)
      P.color.copy(x.l.color)
      P.intensity = clamp((x.w - (balls[g.points.length]?.w ?? 0)) / (x.w * 0.2 + 1e-6)) * x.l.power * 5 * x.fade * x.dim
      P.distance = x.l.reach
      P.updateMatrixWorld()
    })
  }
  const shown = o => {
    for (let p = o; p; p = p.parent) if (!p.visible) return false
    return true
  }

  /** What a wet or polished floor mirrors: the world drawn from under the floor. */
  const mcam = new T.PerspectiveCamera()
  function reflect(g, st, cam) {
    const r = g.r
    mcam.copy(cam, false)
    const p = cam.getWorldPosition(new T.Vector3())
    const d = new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), u = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion)
    const lv = (st.level ?? 0) * 2
    mcam.position.set(p.x, lv - p.y, p.z)
    mcam.up.set(u.x, -u.y, u.z)
    mcam.lookAt(p.x + d.x, lv - p.y - d.y, p.z + d.z)
    mcam.updateMatrixWorld()
    mcam.matrixWorldInverse.copy(mcam.matrixWorld).invert()
    mcam.projectionMatrix.copy(cam.projectionMatrix)
    U.uReflMat.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(mcam.projectionMatrix).multiply(mcam.matrixWorldInverse)
    // Cut away everything below the floor.
    const vp = new T.Plane(new T.Vector3(0, 1, 0), -0.012 - lv / 2).applyMatrix4(mcam.matrixWorldInverse)
    const plane = new T.Vector4(vp.normal.x, vp.normal.y, vp.normal.z, vp.constant)
    const e = mcam.projectionMatrix.elements
    const q = new T.Vector4((Math.sign(plane.x) + e[8]) / e[0], (Math.sign(plane.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14])
    plane.multiplyScalar(2 / plane.dot(q))
    e[2] = plane.x
    e[6] = plane.y
    e[10] = plane.z + 1
    e[14] = plane.w
    mcam.projectionMatrixInverse.copy(mcam.projectionMatrix).invert()
    U.uReflOn.value = 0
    U.uRefl.value = null
    for (const f of st.mirrors) f.visible = false
    r.setRenderTarget(g.refl)
    r.clear()
    r.render(st.scene, mcam)
    for (const f of st.mirrors) f.visible = true
    U.uRefl.value = g.refl.texture
    U.uReflOn.value = 1
    r.shadowMap.autoUpdate = false
  }

  function onSeek(time) {
    lastTime = time
    for (const st of stages) {
      if (!st.out || time < st.start - 1e-4 || time >= st.start + st.length - 1e-4) continue
      const t = time - st.start
      if (!warm) {
        // The very first picture a graphics card makes can differ a little. Throw it away.
        warm = true
        draw(st, t)
        const one = new Uint8Array(4)
        GPU.r.getContext().readPixels(0, 0, 1, 1, 6408, 5121, one)
      }
      draw(st, t)
    }
  }
  window.addEventListener('hf-seek', e => onSeek(e.detail.time))

  // The 3D world is always dark below, so its captions are always white.
  if (window.YapCaptions) {
    const build = window.YapCaptions.build
    window.YapCaptions.build = (el, data) => build(el, { ...data, dark: false })
  }
  Kit.stage3d = (id, o) => new Stage(id, o)
  Kit.stage3d.draw = draw

  // ---------------------------------------------------------------- people
  // One body is a handful of soft tubes and skins laid over a small skeleton. A pose is a list of numbers (where the
  // hips are, how far the back leans, where the hands and feet are); going from one pose to another blends the numbers.
  // Metres, for somebody 1.72 m tall who looks towards +z. L is their left (+x), R their right (-x).
  const BASE = {
    hx: 0, hy: 0.917, hz: 0, tilt: 0, lean: 3, hunch: 6, side: 0, twist: 0, hipTurn: 0, shrug: 0, lay: 0,
    headP: 4, headY: 0, headR: 0,
    // Hands: from the shoulder, x is outwards. Elbow: how far it points out (0 = straight back, 90 = out to the side).
    aLx: 0.07, aLy: -0.525, aLz: 0.05, eL: 22, cL: 0.3, aRx: 0.07, aRy: -0.525, aRz: 0.05, eR: 22, cR: 0.3, pL: 0, pR: 0,
    // A hand on the face: how much, and where on the head (x outwards, y up, z forward).
    iL: 0, iR: 0, tL: 0, tR: 0, tx: 0, ty: 0, tz: 0.13,
    // Hands that lie on the own body, worked out from it (see lying), and the hand that waves. ownL, ownR: that arm goes by its numbers alone.
    crossing: 0, thinking: 0, hiding: 0, palming: 0, akimbo: 0, waving: 0, ownL: 0, ownR: 0,
    // Sitting: how much, and how high the seat is (found by itself). Hands that rest on the thighs: how much, and how far down.
    // slide: the hips come forward on the seat, toes: the feet stand further out, drop: the thighs slope down, fwd: nothing to lean on, step: a foot rest.
    sit: 0, seat: 0.42, desk: 0, deskZ: 0, slide: 0, back: 0, toes: 0, drop: 0, fwd: 0, step: 0, stepZ: 0, rL: 0, rR: 0, rAt: 0.27,
    // On a gym bench: how much. The head, the back and the feet find their place on it by themselves.
    pad: 0,
    // Feet: ankle from the point between the feet on the ground, x outwards. Foot pitch (toes down +) and turn out.
    fLx: 0.095, fLy: 0.085, fLz: 0, gL: 0, oL: 9, fRx: 0.095, fRy: 0.085, fRz: 0, gR: 0, oR: 9, knee: 8, wL: 0, wR: 0,
    // A palm that lies on the ground, or on the bed: how much.
    nL: 0, nR: 0,
    smile: 0.12, open: 0, eyes: 1, brow: 0, frown: 0,
  }
  const both = o => {
    const r = {}
    for (const [k, v] of Object.entries(o)) {
      if (/^[aefgocprtn]B/.test(k)) (r[k[0] + 'L' + k.slice(2)] = v), (r[k[0] + 'R' + k.slice(2)] = v)
      else r[k] = v
    }
    return r
  }
  const POSES = {
    stand: {},
    proud: { lean: -4, hunch: -2, headP: -6, aBx: 0.1, aBy: -0.5, aBz: -0.02, smile: 0.5 },
    tired: { hy: 0.9, lean: 9, hunch: 26, headP: 24, shrug: -0.02, aBx: 0.03, aBy: -0.52, aBz: 0.1, eyes: 0.55, smile: -0.35, brow: 0.5 },
    think: { lean: 2, headP: 8, headR: 7, headY: -10, aRx: -0.12, aRy: 0.01, aRz: 0.15, eR: 60, cR: 0.6, aLx: -0.2, aLy: -0.28, aLz: 0.22, eL: 60, cL: 0.2, thinking: 1, brow: 0.2, smile: -0.05 },
    shrug: { shrug: 0.045, aBx: 0.24, aBy: -0.24, aBz: 0.22, eB: 20, cB: 0.12, pB: 90, headR: 9, brow: 0.5, smile: -0.1 },
    hips: { aBx: 0.06, aBy: -0.41, aBz: -0.03, eB: 60, cB: 0.3, akimbo: 1, lean: -1, smile: 0.25 },
    crossed: { aLx: -0.17, aLy: -0.26, aLz: 0.2, eL: 80, cL: 0.3, aRx: -0.17, aRy: -0.19, aRz: 0.27, eR: 80, cR: 0.3, crossing: 1, lean: -1 },
    lookup: { lean: -5, hunch: -6, headP: -30, aBx: 0.12, aBy: -0.5, aBz: 0.0, cB: 0.25, smile: 0.35 },
    cheer: { lean: -5, hunch: -4, headP: -16, aBx: 0.2, aBy: 0.44, aBz: 0.05, eB: 80, cB: 0.95, shrug: 0.03, smile: 0.9, open: 0.6, fBx: 0.16 },
    wave: { aRx: 0.2, aRy: 0.1, aRz: 0.18, eR: 75, cR: 0.03, waving: 1, smile: 0.7, headR: -5 },
    point: { aRx: 0.02, aRy: -0.02, aRz: 0.55, eR: 30, cR: 0.8, iR: 1, headP: 0 },
    phone: { hunch: 16, headP: 26, aRx: -0.08, aRy: -0.17, aRz: 0.32, eR: 18, cR: 0.55, pR: 90 },
    talk: { aRx: 0.12, aRy: -0.26, aRz: 0.32, eR: 25, cR: 0.2, pR: 60, aLx: 0.08, aLy: -0.34, aLz: 0.24, eL: 25, cL: 0.25, pL: 60, smile: 0.25 },
    hide: { hunch: 24, headP: 20, aBx: -0.09, aBy: 0.1, aBz: 0.18, eB: 60, cB: 0.1, hiding: 1, eyes: 0, smile: -0.4 },
    facepalm: { hunch: 14, headP: 16, aRx: -0.07, aRy: 0.12, aRz: 0.18, eR: 60, cR: 0.15, palming: 1, eyes: 0, smile: -0.2 },
    hug: { aBx: 0.19, aBy: -0.1, aBz: 0.36, eB: 70, cB: 0.08, pB: 25, lean: 5, hunch: 4, smile: 0.7 },
    carry: { aBx: -0.03, aBy: -0.34, aBz: 0.33, eB: 20, cB: 0.35, lean: -4, pB: 90 },
    reach: { lean: 12, hunch: 4, aRx: 0.0, aRy: -0.04, aRz: 0.54, eR: 25, cR: 0.15, headP: 4 },
    push: { hy: 0.84, lean: 18, hunch: 4, headP: -4, aBx: 0.0, aBy: -0.02, aBz: 0.5, eB: 40, cB: 0.02, pB: -90, fLz: 0.24, fRz: -0.36, gR: 28, fRy: 0.12 },
    sit: { sit: 1, rB: 1, hy: 0.55, hz: -0.1, lean: 3, hunch: 9, aBx: 0.02, aBy: -0.36, aBz: 0.28, eB: 40, cB: 0.2, fBz: 0.31, fBx: 0.11, oB: 7 },
    slump: { sit: 1, rB: 1, rAt: 0.22, hy: 0.5, hz: -0.02, tilt: -34, lean: 24, hunch: 34, headP: 24, shrug: -0.012, aBx: 0.03, aBy: -0.46, aBz: 0.2, eB: 26, cB: 0.35, fBz: 0.46, fBx: 0.14, eyes: 0.6, smile: -0.4, brow: 0.6 },
    headback: { sit: 1, rB: 1, rAt: 0.22, hy: 0.5, hz: -0.02, tilt: -14, lean: -16, hunch: 8, headP: -24, aBx: 0.03, aBy: -0.46, aBz: 0.2, eB: 26, cB: 0.35, fBz: 0.46, fBx: 0.14, eyes: 0.25, smile: -0.25, brow: 0.5 },
    drive: { hy: 0.51, hz: -0.03, tilt: -12, lean: -12, hunch: 12, headP: 4, aBx: -0.02, aBy: -0.2, aBz: 0.44, eB: 35, cB: 0.85, fBz: 0.52, fBx: 0.12, gB: -20 },
    floor: { rB: 1, rAt: 0.36, hy: 0.13, hz: -0.1, tilt: -10, lean: 14, hunch: 26, headP: 10, aBx: -0.03, aBy: -0.3, aBz: 0.42, eB: 40, cB: 0.5, fBz: 0.36, fBx: 0.09, knee: 6 },
    kneel: { hy: 0.525, lean: 6, fLx: 0.11, fLz: 0.31, oL: 6, fRx: 0.1, fRz: -0.4, fRy: 0.1, gR: 64, oR: 2, rL: 1, rAt: 0.3 },
    lie: { lay: -90, hy: 0.918, lean: 0, hunch: 0, headP: 0, aBx: 0.155, aBy: -0.495, aBz: -0.09, eB: 60, cB: 0.08, nB: 1, gB: 28, oB: 20, smile: 0 },
    sleep: { lay: -90, hy: 0.918, lean: 0, hunch: 0, headP: 0, headY: 34, aLx: 0.115, aLy: -0.512, aLz: -0.09, eL: 60, aRx: 0.13, aRy: -0.51, aRz: -0.09, cB: 0.08, nB: 1, gB: 28, oB: 20, eyes: 0, smile: 0.1 },
    bench: { lay: -90, pad: 1, hy: 0.918, lean: 0, hunch: 0, headP: 0, aBx: 0.12, aBy: 0.0, aBz: 0.2, eB: 70, cB: 1, fBx: 0.24, fBy: 0.56, fBz: -0.52, gB: 90, oB: 0, brow: -0.5 },
    lift: { lean: -3, hunch: -3, headP: -6, aBx: 0.1, aBy: 0.5, aBz: 0.02, eB: 80, cB: 1, fBx: 0.17, brow: -0.6, smile: -0.1 },
    rack: { lean: -4, headP: -4, aBx: 0.05, aBy: 0.0, aBz: 0.16, eB: 25, cB: 1, fBx: 0.17, brow: -0.6 },
    hang: { lean: 2, aBx: 0.05, aBy: -0.51, aBz: 0.12, eB: 40, cB: 1, fBx: 0.15 },
    curl: { lean: -2, aBx: 0.04, aBy: -0.1, aBz: 0.26, eB: 5, cB: 1, fBx: 0.13, brow: -0.4 },
    squat: { rB: 1, rAt: 0.3, hy: 0.5, hz: -0.2, lean: 6, hunch: 0, headP: -26, tilt: 34, aBx: 0.05, aBy: -0.44, aBz: 0.12, cB: 1, fBx: 0.19, oB: 24, knee: 26, brow: -0.6 },
    dead: { hy: 0.6, hz: -0.25, tilt: 46, lean: 8, hunch: 0, headP: -40, aBx: 0.05, aBy: -0.5, aBz: 0.04, cB: 1, fBx: 0.1, oB: 9, knee: 5, brow: -0.6 },
    air: { hy: 1.12, lean: -4, headP: -14, aBx: 0.26, aBy: 0.3, aBz: 0.04, eB: 80, cB: 0.3, fLy: 0.42, fLz: -0.3, gL: 50, fRy: 0.32, fRz: 0.05, gR: 40, smile: 0.9, open: 0.5 },
  }
  for (const k in POSES) POSES[k] = { ...BASE, ...both(POSES[k]) }
  POSES.jump = POSES.cheer
  // What only the arms, the back and the head do. Whoever sits, kneels or drives stays where they are while they do it.
  const GESTURES = new Set(['think', 'shrug', 'crossed', 'lookup', 'cheer', 'wave', 'point', 'phone', 'talk', 'hide', 'facepalm', 'hug', 'reach', 'carry', 'tired', 'proud'])
  const LOW = new Set(['sit', 'slump', 'headback', 'floor', 'kneel', 'drive', 'lie', 'sleep'])
  const SEATED = ['desk', 'deskZ', 'seat', 'slide', 'back', 'toes', 'drop', 'fwd', 'step', 'stepZ']
  /** A gesture done by somebody who is down in one of the low poses. */
  function gestureIn(low, name) {
    const g = POSES[name], b = POSES[low], r = { ...g }
    for (const k in b) if (/^(sit|h[xyz]|tilt|hipTurn|lay|knee|rAt|[fgow][LR].*)$/.test(k)) r[k] = b[k]
    r.lean = b.lean + g.lean - BASE.lean
    r.hunch = max(b.hunch, g.hunch)
    for (const q of ['L', 'R']) {
      const still = ['x', 'y', 'z'].every(k => g[`a${q}${k}`] === BASE[`a${q}${k}`])
      r[`r${q}`] = still ? b[`r${q}`] : 0
      if (still) for (const k of [`a${q}x`, `a${q}y`, `a${q}z`, `e${q}`, `c${q}`, `p${q}`]) r[k] = b[k]
    }
    return r
  }
  const FACES = {
    neutral: { smile: 0.12, open: 0, eyes: 1, brow: 0, frown: 0 }, happy: { smile: 0.85, open: 0.12, eyes: 0.8, brow: 0.35 }, laugh: { smile: 1, open: 0.85, eyes: 0.12, brow: 0.5 },
    sad: { smile: -0.6, open: 0, eyes: 0.7, brow: 0.9 }, angry: { smile: -0.45, open: 0, eyes: 0.8, brow: -1 }, shock: { smile: -0.05, open: 0.9, eyes: 1.35, brow: 0.8 },
    asleep: { smile: 0.1, open: 0, eyes: 0, brow: 0.1 }, tired: { smile: -0.25, open: 0, eyes: 0.45, brow: 0.5 }, awkward: { smile: 0.35, open: 0.25, eyes: 1.2, brow: 0.7 },
  }

  /** A mesh whose points are laid out again for every frame. */
  class Skin {
    constructor(parts) {
      let nv = 0
      let ni = 0
      for (const p of parts) {
        p.base = nv
        nv += p.nu * p.nv
        ni += p.nu * (p.nv - 1) * 6
      }
      this.parts = parts
      this.pos = new Float32Array(nv * 3)
      this.nor = new Float32Array(nv * 3)
      const color = new Float32Array(nv * 3), surf = new Float32Array(nv * 4), lay = new Float32Array(nv), idx = new Uint32Array(ni)
      let i = 0
      for (const p of parts) {
        for (let v = 0; v < p.nv; v++)
          for (let u = 0; u < p.nu; u++) {
            const k = p.base + v * p.nu + u
            const [c, f] = p.paint(v / (p.nv - 1), u / p.nu)
            color.set([c.r, c.g, c.b], k * 3)
            surf.set(f.slice(0, 4), k * 4)
            lay[k] = f[4] ? f[4] + 16 : 0
            if (v < p.nv - 1) {
              const b = p.base + v * p.nu + ((u + 1) % p.nu)
              idx.set([k, b, b + p.nu, k, b + p.nu, k + p.nu], i)
              i += 6
            }
          }
      }
      const g = new T.BufferGeometry()
      g.setAttribute('position', new T.BufferAttribute(this.pos, 3).setUsage(T.DynamicDrawUsage))
      g.setAttribute('normal', new T.BufferAttribute(this.nor, 3).setUsage(T.DynamicDrawUsage))
      g.setAttribute('color', new T.BufferAttribute(color, 3))
      g.setAttribute('surf', new T.BufferAttribute(surf, 4))
      g.setAttribute('lay', new T.BufferAttribute(lay, 1))
      g.setAttribute('rest', new T.BufferAttribute(new Float32Array(nv * 3), 3))
      g.setAttribute('restN', new T.BufferAttribute(new Float32Array(nv * 3), 3))
      g.setIndex(new T.BufferAttribute(idx, 1))
      this.mesh = new T.Mesh(g, mats().body)
      this.mesh.castShadow = this.mesh.receiveShadow = true
      this.mesh.frustumCulled = false
    }
    /** Remembers the shape as it is now: that is where the cloth is fixed. */
    settle() {
      const a = this.mesh.geometry.attributes
      a.rest.array.set(this.pos)
      a.restN.array.set(this.nor)
      a.rest.needsUpdate = a.restN.needsUpdate = true
    }
    set(p, v, u, x, y, z) {
      const k = (p.base + v * p.nu + u) * 3
      this.pos[k] = x
      this.pos[k + 1] = y
      this.pos[k + 2] = z
    }
    get(p, v, u, to) { const k = (p.base + v * p.nu + u) * 3; return to.set(this.pos[k], this.pos[k + 1], this.pos[k + 2]) }
    finish() {
      const P = this.pos, N = this.nor
      for (const p of this.parts)
        for (let v = 0; v < p.nv; v++)
          for (let u = 0; u < p.nu; u++) {
            const k = (p.base + v * p.nu + u) * 3
            const a = (p.base + v * p.nu + ((u + 1) % p.nu)) * 3, b = (p.base + v * p.nu + ((u + p.nu - 1) % p.nu)) * 3
            const c = (p.base + min(p.nv - 1, v + 1) * p.nu + u) * 3, d = (p.base + max(0, v - 1) * p.nu + u) * 3
            const ax = P[a] - P[b], ay = P[a + 1] - P[b + 1], az = P[a + 2] - P[b + 2]
            const bx = P[c] - P[d], by = P[c + 1] - P[d + 1], bz = P[c + 2] - P[d + 2]
            const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx
            const l = hypot(x, y, z) || 1
            N[k] = x / l
            N[k + 1] = y / l
            N[k + 2] = z / l
          }
      this.mesh.geometry.attributes.position.needsUpdate = true
      this.mesh.geometry.attributes.normal.needsUpdate = true
    }
  }

  const X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0), Z = new T.Vector3(0, 0, 1)
  const NU = 20
  const CS = Array.from({ length: NU }, (_, u) => [cos((u / NU) * PI * 2), sin((u / NU) * PI * 2)])
  /** Two bones between a and c. Returns the joint in the middle, bent towards the pole. */
  function bend(a, c, l1, l2, pole) {
    const d = c.clone().sub(a)
    let l = d.length()
    const reach = (l1 + l2) * 0.998
    if (l > reach) {
      c.copy(a).addScaledVector(d, reach / l)
      l = reach
    }
    d.normalize()
    const x = (l1 * l1 - l2 * l2 + l * l) / (2 * l)
    const h = sqrt(max(0, l1 * l1 - x * x))
    const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize()
    return a.clone().addScaledVector(d, x).addScaledVector(p, h)
  }
  /** A soft tube along two bones, with a rounded joint. radius(s) at s metres from the start: [across, along the bend]. */
  function limb(skin, part, A0, B, C, k, radius, rows, before = 0) {
    const d1 = B.clone().sub(A0), d2 = C.clone().sub(B)
    const A = before ? A0.clone().addScaledVector(d1, -before / (d1.length() || 1)) : A0
    const l1 = d1.length() + before, l2 = d2.length()
    d1.normalize()
    d2.normalize()
    const side = d1.clone().cross(d2)
    if (side.lengthSq() < 1e-5) side.crossVectors(d1, abs(d1.y) > 0.9 ? Z : Y)
    side.normalize()
    k = min(k, l1 * 0.45, l2 * 0.45)
    // In a sharp bend both halves end where they meet, so that nothing folds through itself.
    const mid = d1.clone().add(d2).normalize(), at = B.dot(mid)
    const c = new T.Vector3(), t = new T.Vector3(), n = new T.Vector3()
    for (let v = 0; v < part.nv; v++) {
      const s = rows[v] * (l1 + l2)
      if (s < l1 - k) (c.copy(A).addScaledVector(d1, s), t.copy(d1))
      else if (s > l1 + k) (c.copy(B).addScaledVector(d2, s - l1), t.copy(d2))
      else {
        const u = (s - (l1 - k)) / (2 * k)
        c.copy(B).addScaledVector(d1, -k * (1 - u) ** 2).addScaledVector(d2, k * u * u)
        t.copy(d1).multiplyScalar(1 - u).addScaledVector(d2, u).normalize()
      }
      n.crossVectors(t, side).normalize()
      const [ra, rb] = radius(rows[v], s)
      for (let u = 0; u < NU; u++) {
        const [x, y] = CS[u]
        const px = c.x + side.x * x * ra + n.x * y * rb, py = c.y + side.y * x * ra + n.y * y * rb, pz = c.z + side.z * x * ra + n.z * y * rb
        const over = px * mid.x + py * mid.y + pz * mid.z - at, back = s < l1 ? max(0, over) : min(0, over)
        skin.set(part, v, u, px - mid.x * back, py - mid.y * back, pz - mid.z * back)
      }
    }
    return d2
  }
  const profile = pts => x => {
    let k = 0
    while (k < pts.length - 2 && x > pts[k + 1][0]) k++
    const [a, b] = [pts[k], pts[k + 1]]
    const f = clamp((x - a[0]) / (b[0] - a[0] || 1))
    const e = f * f * (3 - 2 * f)
    return a.slice(1).map((v, i) => lerp(v, b[i + 1], e))
  }

  // ---- hands
  // Wrist at 0, fingers along +y, the palm looks to +z, the thumb is on the +x side. The other hand is its mirror image.
  // A hand is 22 angles: four fingers with [sideways, knuckle, middle, tip] and a thumb with [out, lift] for its three bones.
  const FINGER = [[0.0282, 0.088, 0.063, 0.0118], [0.0095, 0.0925, 0.069, 0.0122], [-0.0095, 0.0905, 0.065, 0.0118], [-0.0272, 0.083, 0.053, 0.0106]]
  const PALM = [[-0.03, 0.019, 0.0145, 0], [0, 0.0245, 0.0178, 0], [0.02, 0.032, 0.0175, 0.001], [0.045, 0.0385, 0.0165, 0.002], [0.068, 0.041, 0.015, 0.002], [0.08, 0.0402, 0.0138, 0.0016], [0.0875, 0.0375, 0.011, 0.001], [0.092, 0.0325, 0.007, 0.0004], [0.094, 0.025, 0.003, 0]]
  const THUMB = { from: [0.0215, 0.014, 0.004], bones: [0.036, 0.03, 0.025], r: 0.0146 }
  const BONE = [0.47, 0.31, 0.24]
  /** The angles of a hand that is simply more or less closed. */
  function curled(curl, spread = 0.12, point = false) {
    const a = []
    for (let k = 0; k < 4; k++) {
      const q = clamp(point && k === 0 ? 0.03 : curl * (1 + k * 0.04) + 0.04)
      a.push(((1.5 - k) * spread * (1 - q * 0.8)) / DEG, q * 82, q * 98, q * 62)
    }
    const q = clamp(curl)
    a.push(39, lerp(12, 26, q), lerp(16, -12, q), lerp(13, 30, q), lerp(0, -45, q), lerp(0, 17, q))
    return a
  }
  /** The joints of one finger (0 to 3) or the thumb (4), as points. */
  function jointsOf(a, k) {
    if (k === 4) {
      const p = [new T.Vector3(...THUMB.from)]
      for (let j = 0; j < 3; j++) {
        const o = a[16 + j * 2] * DEG, l = a[17 + j * 2] * DEG
        p.push(p[j].clone().add(new T.Vector3(sin(o) * cos(l), cos(o) * cos(l), sin(l)).multiplyScalar(THUMB.bones[j])))
      }
      return p
    }
    const [x, y, l] = FINGER[k]
    const side = a[k * 4] * DEG
    const p = [new T.Vector3(x, y - 0.012, 0)]
    let ang = 0
    for (let j = 0; j < 3; j++) {
      ang += a[k * 4 + 1 + j] * DEG
      p.push(p[j].clone().addScaledVector(new T.Vector3(sin(side) * cos(ang), cos(ang) * cos(side), sin(ang)), l * BONE[j] + (j === 0 ? 0.012 : 0)))
    }
    return p
  }
  const thick = (k, j) => (k === 4 ? THUMB.r - 0.001 * j : FINGER[k][3] * (1.04 - 0.09 * j))
  function handGeo(a, c, fine = 1) {
    const m = new Model({ color: c, mat: 'skin' })
    const n = fine > 1 ? 18 : 12
    m.loft(PALM.map(([y, w, d, z]) => ringY(y, w, d, { n: fine > 1 ? 32 : 18, square: 2.8, z, x: y > 0.03 ? -0.001 : 0 })))
    for (let k = 0; k < 5; k++) {
      const p = jointsOf(a, k), pts = [k === 4 ? p[0] : p[0].clone().add(new T.Vector3(0, -0.012, 0.004))]
      for (let j = 0; j < 3; j++) pts.push(p[j].clone().lerp(p[j + 1], 0.55), p[j + 1])
      const r = k === 4 ? THUMB.r : FINGER[k][3]
      m.tube(pts, k === 4 ? u => r - 0.003 * u + 0.0022 * exp(-((u / 0.22) ** 2)) : u => r * (1.04 - 0.24 * u - 0.22 * exp(-((u / 0.12) ** 2))), { n, steps: fine > 1 ? 28 : 15 })
    }
    // The knuckles close the palm where the fingers bend away from it.
    m.tube([[0.0262, 0.0752, 0.001], [0.0095, 0.079, 0.0014], [-0.0095, 0.0776, 0.0014], [-0.0246, 0.0716, 0.001]], u => 0.0108 + 0.0008 * sin(u * PI), { n, steps: 12 })
    // The ball of the thumb, so that it grows out of the palm wherever it points.
    const t = jointsOf(a, 4)
    m.tube([[0.011, 0.002, 0.006], [0.018, 0.013, 0.007], t[0].clone().lerp(t[1], 0.55).toArray()], u => 0.0118 + 0.0036 * sin(u * PI), { n, steps: 8 })
    return m.mesh().geometry
  }
  const UPPER = 0.285, LOWER = 0.255
  /** Which way the elbow points. */
  function elbow(A, s, rise, yaw) {
    const e = A.e * DEG, down = clamp(-A.y / 0.4)
    return new T.Vector3(s * sin(e), lerp(-0.25 * (1 - down) - 0.15, 0.1, smooth(-0.1, 0.3, rise)), -cos(e)).applyQuaternion(yaw)
  }
  /** An arm that holds something keeps its elbow down and near the body. */
  const holdPole = (pole, s, yaw, x, rise, far = 0.5) => pole.clone().normalize().lerp(new T.Vector3(s * lerp(0.55, 1, smooth(-0.04, 0.2, rise) * smooth(0.27, 0.38, far)), lerp(-1, -0.25, smooth(-0.04, 0.2, rise) * smooth(0.27, 0.38, far)), -0.45).applyQuaternion(yaw).normalize(), x * smooth(-0.55, -0.3, rise))
  /** An empty hand goes on where the forearm points; the palm looks inwards unless it is told to turn. */
  function wristOf(d, turnUp, s, yaw, faceDir, touch, reachDir, grip) {
    const roll = turnUp * DEG
    // Inwards, up or in between; where the arm itself points that way, the palm rolls around it.
    const palm = new T.Vector3(-s * cos(roll), 0, 0).applyQuaternion(yaw).add(new T.Vector3(0, sin(roll), 0))
    palm.addScaledVector(d, -palm.dot(d))
    const clear = smooth(0.3, 0.6, palm.length())
    palm.normalize().multiplyScalar(clear).addScaledVector(inwards(d, s, yaw).applyAxisAngle(d, -s * roll), 1 - clear)
    if (roll > PI / 2) palm.lerp(new T.Vector3(0, 0, 1).applyQuaternion(yaw).add(new T.Vector3(0, -0.6, 0)), smooth(PI / 2, PI * 0.97, roll))
    if (faceDir) palm.lerp(faceDir, touch)
    if (grip > 0 && reachDir) palm.lerp(new T.Vector3(-s * 0.35, -0.75, 0.55).applyQuaternion(yaw), grip * 0.7)
    const y = d.clone()
    palm.addScaledVector(y, -palm.dot(y))
    if (palm.lengthSq() < 1e-4) palm.set(0, 0, 1).addScaledVector(y, -y.z)
    palm.normalize()
    // Relaxed wrists bend a little towards the palm.
    y.applyAxisAngle(new T.Vector3().crossVectors(y, palm).normalize(), 0.14).normalize()
    palm.addScaledVector(y, -palm.dot(y)).normalize()
    return { y, palm }
  }
  // ---- an arm and the body it belongs to
  // The trunk is an oval that goes up the spine: [height, half as wide, half as deep, how far forward].
  const TRUNK = [[-0.3, 0.11, 0.075, 0], [-0.2, 0.135, 0.095, 0], [-0.08, 0.157, 0.113, 0], [0, 0.159, 0.116, 0.001], [0.22, 0.149, 0.11, 0.005], [0.46, 0.163, 0.118, 0.009], [0.67, 0.178, 0.12, 0.007], [0.82, 0.187, 0.108, 0], [0.92, 0.143, 0.083, -0.006], [1, 0.058, 0.055, -0.002]]
  function trunkOf(spine, fat, w) {
    const n = spine.length - 1, e = 2.35, A = [X, Y, Z].map(v => spine.map(k => v.clone().applyQuaternion(k.q)))
    const row = f => {
      let k = 0
      while (k < TRUNK.length - 2 && f > TRUNK[k + 1][0]) k++
      const a = TRUNK[k], b = TRUNK[k + 1], u = clamp((f - a[0]) / (b[0] - a[0])), g = lerp(fat, 1, smooth(0.7, 0.95, f)) * (f > 0.85 ? 1 : w)
      return [lerp(a[1], b[1], u) * g, lerp(a[2], b[2], u) * g, lerp(a[3], b[3], u)]
    }
    const at = f => {
      const x = clamp(f) * n, i = min(n - 1, floor(x)), u = x - i
      return { p: spine[i].p.clone().lerp(spine[i + 1].p, u).addScaledVector(A[1][i], f < 0 ? f * 0.565 : 0), q: spine[i].q.clone().slerp(spine[i + 1].q, u) }
    }
    /** How far a point is outside (below 0 it is inside), and which way is out. */
    const out = p => {
      let f = 0, i = 0, u = 0, far = 1e9, past = 0, h = 0
      for (let k = 0; k <= n; k++) {
        const c = spine[k].p, y = A[1][k], x = p.x - c.x, v = p.y - c.y, z = p.z - c.z, g = x * y.x + v * y.y + z * y.z, l = x * x + v * v + z * z - g * g
        if (k === 0 && g < 0) (f = g / 0.565), (past = max(0, -0.3 - f) * 0.565), (far = l)
        if (k > 0 && h >= 0 && g < 0 && l < far) (u = h / (h - g)), (i = k - 1), (f = (i + u) / n), (far = l), (past = 0)
        if (k === n && g >= 0 && l < far) (i = n - 1), (u = 1), (f = 1), (past = g)
        h = g
      }
      const [a, b, fore] = row(f), c = spine[i].p, d = spine[i + 1].p, m = f < 0 ? f * 0.565 : 0, S = A[0][i], Q = A[2][i], V = A[1][i]
      const X0 = p.x - lerp(c.x, d.x, u) - V.x * m, Y0 = p.y - lerp(c.y, d.y, u) - V.y * m, Z0 = p.z - lerp(c.z, d.z, u) - V.z * m
      const x = (X0 * S.x + Y0 * S.y + Z0 * S.z) / a, z = (X0 * Q.x + Y0 * Q.y + Z0 * Q.z - fore) / b
      const r = (abs(x) ** e + abs(z) ** e) ** (1 / e)
      if (r < 0.02) return { d: -b, n: Q.clone(), f }
      const gx = Math.sign(x) * (abs(x) / r) ** (e - 1) / a, gz = Math.sign(z) * (abs(z) / r) ** (e - 1) / b, g = hypot(gx, gz)
      return { d: max((r - 1) / g, past), n: S.clone().multiplyScalar(gx / g).addScaledVector(Q, gz / g), f }
    }
    /** A spot on it: how high, how far around (0 is the front, 90 their left side), how far off the cloth. */
    const on = (f, turn, off = 0) => {
      const { p, q } = at(f), [a, b, fore] = row(f), x = sin(turn * DEG), z = cos(turn * DEG), r = (abs(x / a) ** e + abs(z / b) ** e) ** (-1 / e)
      const N = new T.Vector3(Math.sign(x) * abs(x / a) ** (e - 1) / a, 0, Math.sign(z) * abs(z / b) ** (e - 1) / b).normalize().applyQuaternion(q)
      return { p: new T.Vector3(x * r, 0, z * r + fore).applyQuaternion(q).add(p).addScaledVector(N, off), n: N, q }
    }
    return { at, row, out, on }
  }
  /** From one spot to another as an arm goes: around the shoulder, a little outwards when it is a long way. */
  function arc(S0, a, b, x, s) {
    if (x <= 0) return a.clone()
    if (x >= 1) return b.clone()
    const p = a.clone().sub(S0), q = b.clone().sub(S0), l = p.length(), m = q.length()
    p.multiplyScalar(1 / (l || 1))
    q.multiplyScalar(1 / (m || 1))
    const w = Math.acos(clamp(p.dot(q), -1, 1)), k = sin(w)
    const d = k < 0.05 ? p.lerp(q, x) : p.multiplyScalar(sin((1 - x) * w) / k).addScaledVector(q, sin(x * w) / k)
    return d.add(new T.Vector3(s * 0.5, 0, 0.35).multiplyScalar(sin(x * PI) * smooth(1.1, 2.6, w))).normalize().multiplyScalar(lerp(l, m, x)).add(S0)
  }
  /** Turns the elbow around the line from the shoulder to the wrist until the arm keeps out of every body in the list. */
  function clearOf(S0, W0, pole, r, bodies) {
    const d = W0.clone().sub(S0), l = min(d.length(), (UPPER + LOWER) * 0.998)
    d.normalize()
    const x = (UPPER * UPPER - LOWER * LOWER + l * l) / (2 * l), h = sqrt(max(0, UPPER * UPPER - x * x))
    const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), q = d.clone().cross(p), C = S0.clone().addScaledVector(d, x)
    const E = new T.Vector3(), v = new T.Vector3()
    const deep = (c, s) => {
      E.copy(C).addScaledVector(p, h * c).addScaledVector(q, h * s)
      let sum = 0
      for (const b of bodies) {
        // Sleeve and chest press each other flat a little; the upper arm grows out of the own shoulder.
        for (const u of [0.45, 0.7, 0.95]) sum += max(0, (b.other ? 0.95 * r : lerp(-0.03, 0.5 * r, smooth(0.3, 0.9, u))) - b.out(v.copy(S0).lerp(E, u)).d) ** 2
        for (const u of [0.15, 0.4, 0.65, 0.9]) sum += max(0, (b.other ? 0.95 : 0.45) * r - b.out(v.copy(E).lerp(W0, u)).d) ** 2
        for (const u of [0.55, 0.95, 1.2, 1.45, 1.7]) sum += max(0, 0.092 * b.head.scale.x + r - (u < 1 ? v.copy(S0).lerp(E, u) : v.copy(E).lerp(W0, u - 1)).distanceTo(b.head.position)) ** 2
      }
      return sum
    }
    const now = deep(1, 0)
    if (now <= 1e-7) return p
    // The mean of all turns, the good ones count most: so it glides and never jumps.
    const best = new T.Vector3()
    let all = 0
    const list = Array.from({ length: 32 }, (_, k) => { const c = cos((k / 32) * PI * 2), s = sin((k / 32) * PI * 2); return [c, s, 1 - c + deep(c, s) * 4000 + 3 * max(0, E.y - max(S0.y, W0.y)) ] })
    const low = min(...list.map(k => k[2]))
    for (const [c, s, k] of list) { const g = exp((low - k) * 12); all += g; best.addScaledVector(p, c * g).addScaledVector(q, s * g) }
    return p.lerp(best.multiplyScalar(1 / all).normalize(), smooth(0, 0.045, sqrt(now))).normalize()
  }
  /** How deep two lower arms with their hands go into each other. Arms that lie on each other touch and no more. */
  function clashOf(a, b) {
    const p = new T.Vector3(), d = new T.Vector3()
    let deep = 0
    for (let i = 1; i < 10; i++) {
      const hand = i > 6
      hand ? p.copy(b.W).addScaledVector(b.y, (i - 6) * 0.045) : p.copy(b.E).lerp(b.W, i / 6)
      for (const [q, v, l, r] of [[a.E, d.copy(a.W).sub(a.E).clone(), 1, a.r], [a.W, a.y, 0.14, 0.016]]) {
        const u = clamp(p.clone().sub(q).dot(v) / v.lengthSq(), 0, l)
        deep = max(deep, r + (hand ? 0.016 : b.r) - 0.014 - p.distanceTo(d.copy(q).addScaledVector(v, u)))
      }
    }
    return deep
  }
  /** The palm of a hand that only hangs there looks inwards, and at the body when the hand points across it. */
  const inwards = (y, s, yaw) => {
    const x = X.clone().applyQuaternion(yaw), v = x.clone().multiplyScalar(-s).addScaledVector(Z.clone().applyQuaternion(yaw), -1.4 * smooth(0.6, 0.95, -s * y.dot(x)))
    return v.addScaledVector(y, -v.dot(y)).normalize()
  }
  /**
   * Turns a hand part of the way to where it shall point and look. The palm rolls the way a lower arm can: never with the
   * thumb down around the outside. Goes over f, so that several can follow each other.
   */
  function between(f, y, palm, x, s, yaw) {
    const roll = (y, p) => { const v = inwards(y, s, yaw); return atan2(v.clone().cross(p).dot(y), v.dot(p)) }
    const a = lerp(roll(f.y, f.palm), roll(y, palm), x)
    f.y.lerp(y, x).normalize()
    f.palm.copy(inwards(f.y, s, yaw).applyAxisAngle(f.y, a))
    return quat(f.y.clone().cross(f.palm), f.y, f.palm)
  }
  const HANDS = new Map()
  /** Every position of a hand is made once. */
  function handFor(a, color, fine = 1) {
    const key = `${fine}|${color}|${a.map(x => Math.round(x)).join()}`
    if (!HANDS.has(key)) HANDS.set(key, handGeo(a.map(x => Math.round(x)), color, fine))
    return HANDS.get(key)
  }
  const mixed = (a, b, x) => (x <= 0 ? a : x >= 1 ? b : a.map((v, i) => lerp(v, b[i], x)))

  // ---- things that can be held
  /** Points on the outside of a thing around a spot, in its own measure times its size (metres), about 3 mm apart. */
  function skinOf(g, spot, R) {
    g.updateWorldMatrix(true, true)
    const inv = g.matrixWorld.clone().invert(), out = [], m = new T.Matrix4()
    const size = g.getWorldScale(new T.Vector3()).x
    const V = () => new T.Vector3(), a = V(), b = V(), c = V()
    const dist = (p, q) => hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2])
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2]
    // Big triangles are cut in four until they are small; what lies far from the spot is left out on the way.
    const cover = (p, q, r, deep) => {
      const l = max(dist(p, q), dist(q, r), dist(r, p))
      const x = (p[0] + q[0] + r[0]) / 3 - spot.x, y = (p[1] + q[1] + r[1]) / 3 - spot.y, z = (p[2] + q[2] + r[2]) / 3 - spot.z
      if (hypot(x, y, z) > R + l) return
      if (l > 0.006 && deep < 12) {
        const u = mid(p, q), v = mid(q, r), w = mid(r, p)
        cover(p, u, w, deep + 1); cover(u, q, v, deep + 1); cover(w, v, r, deep + 1); cover(u, v, w, deep + 1)
      } else out.push(x + spot.x, y + spot.y, z + spot.z, p[0], p[1], p[2])
    }
    shapes(g, o => {
      if (!o.isMesh || !o.castShadow || !o.geometry?.attributes.position) return
      m.multiplyMatrices(inv, o.matrixWorld)
      const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count
      const at = (v, k) => v.fromBufferAttribute(P, I ? I.getX(k) : k).applyMatrix4(m).multiplyScalar(size).toArray()
      for (let i = 0; i < n; i += 3) cover(at(a, i), at(b, i + 1), at(c, i + 2), 0)
    })
    return out
  }
  /** How far the nearest point is from a bone, less the thickness of the finger. */
  function gapTo(pts, a, b, r) {
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l2 = dx * dx + dy * dy + dz * dz
    let best = 1
    for (let i = 0; i < pts.length; i += 3) {
      const x = pts[i] - a.x, y = pts[i + 1] - a.y, z = pts[i + 2] - a.z
      let u = (x * dx + y * dy + z * dz) / l2
      u = u < 0 ? 0 : u > 1 ? 1 : u
      const ex = x - dx * u, ey = y - dy * u, ez = z - dz * u
      const d = ex * ex + ey * ey + ez * ez
      if (d < best) best = d
    }
    return sqrt(best) - r
  }
  const near = (pts, f) => {
    const out = []
    for (let i = 0; i < pts.length; i += 3) if (f(pts[i], pts[i + 1], pts[i + 2])) out.push(pts[i], pts[i + 1], pts[i + 2])
    return new Float32Array(out)
  }
  /** Points on the outside of a hand, so that a second hand can lie on it. */
  function skinOfHand(a, bones = [0, 1, 2, 3, 4]) {
    const out = []
    for (const k of bones) {
      const p = jointsOf(a, k)
      for (let j = 0; j < 3; j++) {
        const r = thick(k, j), d = p[j + 1].clone().sub(p[j]).normalize()
        const s = new T.Vector3(1, 0, 0).addScaledVector(d, -d.x).normalize(), t = d.clone().cross(s)
        for (let u = 0; u <= 1; u += 0.2) for (let q = 0; q < 8; q++)
          out.push(...p[j].clone().lerp(p[j + 1], u).addScaledVector(s, cos(q * PI / 4) * r).addScaledVector(t, sin(q * PI / 4) * r).toArray())
      }
    }
    return out
  }
  /**
   * Closes a hand on the points of a thing (both in the measure of the hand). Every finger closes from the knuckle on: a
   * bone that touches stops, the bones after it go on until they touch too. A finger that misses goes with its neighbour.
   */
  const OPEN = {
    wrap: [6, 14, 16, 10, 2, 12, 16, 10, -3, 12, 16, 10, -8, 14, 18, 12, 22, 78, 16, 66, 10, 52],
    flat: [5, -10, 4, 2, 1.5, -10, 4, 2, -2, -10, 4, 2, -6, -10, 4, 2, 24, 74, 14, 58, 8, 40],
    top: [4, 26, 22, 16, 1, 24, 22, 16, -2, 24, 22, 16, -5, 26, 22, 16, 8, 62, 6, 62, 4, 60],
  }
  const RATE = { wrap: [3, 3.4, 2.2], flat: [2.4, 1.6, 1], top: [3, 1.5, 0.8] }
  function closeOn(points, kind = 'wrap') {
    const pts = near(points, (x, y, z) => x > -0.075 && x < 0.09 && y > -0.03 && y < 0.2 && z > -0.045 && z < 0.17)
    const a = [...OPEN[kind]]
    const LIMIT = [92, 108, 72]
    const missed = []
    for (let k = 0; k < 4; k++) {
      let free = 0, touched = false
      for (let s = 0; s < 60 && free < 3; s++) {
        const old = a.slice(k * 4, k * 4 + 4)
        let moved = false
        for (let j = free; j < 3; j++) if (a[k * 4 + 1 + j] < LIMIT[j]) (a[k * 4 + 1 + j] += RATE[kind][j]), (moved = true)
        if (!moved) break
        const p = jointsOf(a, k)
        let hit = -1
        for (let j = 2; j >= free; j--) if (gapTo(pts, p[j], p[j + 1], thick(k, j) - 0.0012) < 0) { hit = j; break }
        if (hit < 0) continue
        touched = true
        // Not further than the touch, for this bone and all before it.
        for (let j = 0; j < 3; j++) a[k * 4 + 1 + j] = old[1 + j]
        free = hit + 1
      }
      if (!touched) missed.push(k)
    }
    for (const k of missed) {
      const n = [k - 1, k + 1, k - 2, k + 2, k - 3, k + 3].find(q => q >= 0 && q < 4 && !missed.includes(q))
      const d = n === undefined ? curled(kind === 'flat' ? 0.12 : 0.55) : a
      for (let j = 1; j < 4; j++) a[k * 4 + j] = min(LIMIT[j - 1], d[(n ?? k) * 4 + j] * (1 + 0.05 * abs(k - (n ?? k))))
    }
    // The thumb comes from the other side. It tries a few directions and keeps the one that lies on the thing best.
    const all = new Float32Array([...pts, ...skinOfHand(a, [0, 1, 2])])
    let best = null
    for (const out of kind === 'top' ? [14, 4, -6, -16] : [34, 24, 14, 4, -8]) {
      const b = [...a]
      let free = 0
      let lift = [OPEN[kind][17] + 14, OPEN[kind][19] + 14, OPEN[kind][21] + 14]
      const put = () => { for (let j = 0; j < 3; j++) (b[16 + j * 2] = out * (1 - 0.35 * j)), (b[17 + j * 2] = lift[j]) }
      const start = [...lift]
      for (let s = 0; s < 70 && free < 3; s++) {
        const old = [...lift]
        for (let j = free; j < 3; j++) lift[j] -= 2.2 + (j - free) * 0.9
        // Joints of a thumb bend about 60 and 75 degrees at most.
        if (lift[0] - lift[1] > 55) lift[1] = lift[0] - 55
        if (lift[1] - lift[2] > 70) lift[2] = lift[1] - 70
        if (lift[free] < -30) { lift = old; break }
        put()
        const p = jointsOf(b, 4)
        let hit = -1
        for (let j = 2; j >= free; j--) if (gapTo(all, p[j], p[j + 1], thick(4, j) - 0.0012) < 0) { hit = j; break }
        if (hit < 0) continue
        lift = old
        free = hit + 1
      }
      put()
      const p = jointsOf(b, 4)
      const gap = max(0, gapTo(pts, p[2], p[3], thick(4, 2))) + 0.4 * max(0, gapTo(pts, p[1], p[2], thick(4, 1)))
      const score = gap + 0.00012 * abs(out - 16) + (start[0] === lift[0] ? 0.02 : 0)
      if (!best || score < best.score) best = { score, b, gap }
    }
    return { closed: best.b, thumbGap: best.gap, missed }
  }
  /** The same hand, a little more open: how it looks just before it takes the thing. */
  function opened(closed, kind) {
    const a = closed.map((v, i) => lerp(v, OPEN[kind][i], 0.8))
    for (let k = 0; k < 4; k++) (a[k * 4 + 1] = min(a[k * 4 + 1], closed[k * 4 + 1] - 6)), (a[k * 4 + 2] = min(a[k * 4 + 2], closed[k * 4 + 2] * 0.55 + 4))
    a[17] = max(a[17], closed[17] + 12)
    a[19] = max(a[19], closed[19] + 14)
    a[21] = max(a[21], closed[21] + 14)
    return a
  }
  // ---- taking, holding, giving, putting down
  // The thing leads and the hands follow. Where a thing is at a moment comes from its own list of steps (it rests, it is
  // carried by this person, it is held out, it is carried by the other one), and every hand that is on it is worked out
  // from the thing. So nothing slides in a hand, and two hands can be on one thing without a jump.
  const calm = x => { x = clamp(x); return x * x * x * (10 + x * (6 * x - 15)) }
  const span = (a, b, t) => calm((t - a) / max(1e-4, b - a))
  /** The way of a hand: like real ones it is fastest a little before the middle. */
  const swing = (a, b, t) => calm(clamp((t - a) / max(1e-4, b - a)) ** 0.86)
  /** Fingers do not close together: the thumb first, then from the first finger to the little one. */
  const closing = (a, b, from, to, t) => a.map((v, i) => { const d = i > 15 ? 0 : 0.012 + 0.022 * (i >> 2); return lerp(v, b[i], smooth(from + d, to + d, t)) })
  const quat = (x, y, z) => new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
  const heading = v => atan2(v.x, v.z)
  const spun = a => new T.Quaternion().setFromAxisAngle(Y, a)
  const flatten = v => new T.Vector3(v.x, 0, v.z).normalize()
  /** Where the palm ends towards the thing, for a point beside it. */
  function palmAt(x, y) {
    if (y < PALM[0][0] || y > PALM[PALM.length - 1][0]) return -1
    let k = 0
    while (k < PALM.length - 2 && PALM[k + 1][0] < y) k++
    const [a, b] = [PALM[k], PALM[k + 1]], u = clamp((y - a[0]) / (b[0] - a[0]))
    const w = lerp(a[1], b[1], u), d = lerp(a[2], b[2], u), q = abs(x) / w
    return q >= 1 ? -1 : d * (1 - q ** 2.8) ** (1 / 2.8) + lerp(a[3], b[3], u)
  }
  /** How something is held, when nobody says so: from its measures alone. */
  function gripOf(g, one = false) {
    const own = g.grip && typeof g.grip === 'object' ? g.grip : null
    const s = g.getWorldScale(new T.Vector3()).x
    const b = boxOf(g, true)
    if (b.isEmpty()) b.set(new T.Vector3(-0.03, 0, -0.03), new T.Vector3(0.03, 0.1, 0.03))
    const size = b.getSize(new T.Vector3()).multiplyScalar(s), mid = b.getCenter(new T.Vector3())
    const d = [size.x, size.y, size.z], order = [0, 1, 2].sort((p, q) => d[p] - d[q])
    const axis = k => new T.Vector3(k === 0 ? 1 : 0, k === 1 ? 1 : 0, k === 2 ? 1 : 0)
    let kind = own?.kind ?? (typeof g.grip === 'string' ? g.grip : null)
    if (!kind) {
      if (g.isGrip) kind = 'bar'
      else if (g.isPhone) kind = 'phone'
      else if (d[order[0]] < 0.04 && d[order[1]] > 0.045) kind = 'flat'
      else if (d[order[1]] < 0.1) kind = order[2] === 1 || d[order[2]] < 0.13 ? 'wrap' : 'bar'
      // Big things take two hands. In one hand they hang from their top, which is where a handle is.
      else kind = one ? 'hang' : 'sides'
    }
    const at = own?.at ? vec(own.at) : mid.clone()
    if (kind === 'hang' && !own?.at) at.y = b.max.y - 0.011 / s
    if (kind === 'wrap' && !own?.at) at.y = b.min.y + (b.max.y - b.min.y) * (own?.up ?? (size.y > 0.2 ? 0.4 : 0.48))
    const along = own?.along ? (typeof own.along === 'string' ? axis('xyz'.indexOf(own.along)) : vec(own.along).normalize()) : kind === 'wrap' ? Y.clone() : axis(kind === 'flat' ? order[0] : kind === 'hang' ? (d[0] >= d[2] ? 0 : 2) : order[2])
    // What carries something, like a plate, stays level.
    const open = own?.open ?? g.userData.open ?? false
    const level = own?.level ?? (kind === 'flat' && g.children.some(c => c.userData.guest === g && !c.isLamp))
    return { kind, at, along, level, open, round: own?.round ?? !own?.palm, palm: own?.palm ? vec(own.palm).normalize() : null, box: b, size, s, thin: own?.thin ?? d[order[0]] }
  }

  /** On one knee: the numbers of the lower body. The key says which foot stands in front. */
  const KNEE = { L: { hy: 0.525, hz: 0, tilt: 0, fLx: 0.11, fLy: 0.085, fLz: 0.31, gL: 0, oL: 6, fRx: 0.1, fRy: 0.1, fRz: -0.4, gR: 64, oR: 2, knee: 6, wR: 0 } }
  // Lower still, for what stands on the ground: sitting on the heel of that knee.
  const HEEL = { L: { hy: 0.315, hz: -0.05, tilt: 0, fLx: 0.13, fLy: 0.085, fLz: 0.2, gL: 0, oL: 10, fRx: 0.13, fRy: 0.13, fRz: -0.11, gR: 62, oR: 8, knee: 10, wR: 34 } }
  for (const q of [KNEE, HEEL]) q.R = Object.fromEntries(Object.entries(q.L).map(([k, v]) => [k.replace(/^([fgow])([LR])/, (_, a, b) => a + (b === 'L' ? 'R' : 'L')), v]))
  const SQUAT = { hy: 0.5, hz: -0.12, tilt: 0, fLx: 0.21, fRx: 0.21, fLy: 0.085, fRy: 0.085, fLz: 0, fRz: 0, oL: 32, oR: 32, gL: 0, gR: 0, knee: 42 }
  /** How far the back leans until a wrist that is so far away and so much lower is reached. The hips may be lower already. */
  function leanFor(far, down) {
    for (let lean = 0; lean < 80; lean += 1.5) {
      // The back bends little by little, as it is drawn, and the hips go back a bit to keep the balance.
      let f = far + 0.05 * sin(lean * DEG), v = down
      for (let k = 0; k < 10; k++) {
        const q = lean * smooth(0, 0.7, k / 12) * DEG
        f -= 0.047 * sin(q)
        v -= 0.047 * (1 - cos(q))
      }
      if (hypot(f, v) < 0.52) return lean
    }
    return 80
  }
  /** How forced it looks when this person has a hand at a point. 0 is easy, 1 and more is not. */
  function strain(P, side, M) {
    const v = M.clone().sub(P.at).multiplyScalar(1 / P.s), s = side === 'L' ? 1 : -1
    const own = (v.x * P.ahead.z - v.z * P.ahead.x) * s, front = v.dot(P.ahead) - P.fore, up = v.y - (1.36 + P.rise)
    const d = hypot(own - 0.155, front, up), away = atan2(abs(own - 0.12), front)
    const over = (x, a, b) => (max(0, x - a) / b) ** 2
    const lean = leanFor(max(0, hypot(own - 0.155, front) - 0.07), -up)
    return over(lean, P.sits ? 8 : 16, 22) + over(d, 0.62, 0.1) + over(-d, -0.27, 0.08) + over(away, 0.55, 0.5) + over(-own, 0.0, 0.08) + over(abs(up + 0.27), 0.1, 0.16) + (P.sits ? over(-v.y, -(1.05 + P.rise), 0.05) : 0)
  }

  const shoulderOf = (z, side) => z.at.clone().addScaledVector(new T.Vector3(z.ahead.z, 0, -z.ahead.x), (side === 'L' ? 0.155 : -0.155) * z.s).addScaledVector(z.ahead, z.fore * z.s).setY(z.at.y + (1.36 + z.rise) * z.s)
  /** Which way the forearm points, seen from above, when this hand is at a point. The hand should go on in that direction. */
  function foreDir(me, side, at) {
    const s = side === 'L' ? 1 : -1, right = new T.Vector3(me.ahead.z, 0, -me.ahead.x), sh = me.shoulder(side), arm = flatten(at.clone().sub(sh))
    const w = at.clone().addScaledVector(arm, -0.08 * me.s), d = w.clone().sub(sh), l = d.length(), most = (UPPER + LOWER) * 0.97 * me.s
    // What the arm does not reach, the back brings.
    if (l > most) sh.add(d.multiplyScalar(1 - most / l))
    const E = bend(sh, w, UPPER * me.s, LOWER * me.s, right.clone().multiplyScalar(s * 0.34).add(new T.Vector3(0, -1, 0)).addScaledVector(me.ahead, -0.45))
    const f = w.sub(E).setY(0)
    return f.length() < 0.05 * me.s ? arm : flatten(f.normalize().multiplyScalar(0.8).addScaledVector(arm, 0.2))
  }

  // Lying down and getting up again go through sitting. Numbers over the time of the whole movement, in the measure of the
  // person: height of the hips (y) and how far they are from where they lie (z), how far the whole back lies (lam), how it
  // bends, where the feet are, and where the hands stand on the ground, all seen from the hips when they lie.
  const table = (ts, o) => { const f = Object.entries(o).map(([k, vs]) => [k, curve(ts, vs)]); return x => Object.fromEntries(f.map(([k, c]) => [k, c(x)])) }
  const DOWN = table([0, 0.14, 0.28, 0.42, 0.5, 0.58, 0.7, 0.82, 0.92, 1], {
    y: [0.917, 0.8, 0.52, 0.25, 0.125, 0.12, 0.12, 0.12, 0.12, 0.12], z: [0.3, 0.235, 0.1, 0, -0.01, 0, 0, 0, 0, 0],
    lam: [0, 0, 0, -4, -8, -16, -42, -72, -86, -90], lean: [3, 20, 36, 30, 16, 8, 0, 0, 0, 0], hunch: [6, 12, 20, 24, 28, 32, 34, 24, 8, 0], head: [0, 2, -8, -6, 0, 10, 22, 16, 4, 0],
    foot: [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.42, 0.68, 0.82, 0.833], toe: [0, 0, 0, 0, 0, 0, -14, -36, -56, -62],
    hand: [-0.3, -0.3, -0.3, -0.29, -0.28, -0.28, -0.25, -0.12, 0.02, 0.05], point: [120, 120, 120, 120, 120, 116, 92, 48, 14, 8],
    nL: [0, 0, 0, 0.8, 1, 1, 1, 1, 1, 1], nR: [0, 0, 0, 0, 0.4, 1, 1, 1, 1, 1],
  })
  const UP = table([0, 0.1, 0.22, 0.36, 0.46, 0.57, 0.7, 0.85, 1], {
    y: [0.12, 0.12, 0.12, 0.12, 0.13, 0.3, 0.58, 0.84, 0.917], z: [0, 0, 0, 0, 0.01, 0.08, 0.19, 0.275, 0.3],
    lam: [-90, -80, -48, -15, -5, 0, 0, 0, 0], lean: [0, 0, 4, 16, 34, 44, 38, 17, 3], hunch: [0, 24, 34, 26, 22, 18, 14, 9, 6], head: [0, 16, 20, 4, -6, -14, -12, -5, 0],
    foot: [0.833, 0.76, 0.5, 0.32, 0.3, 0.3, 0.3, 0.3, 0.3], toe: [-62, -50, -20, -2, 0, 0, 0, 0, 0],
    hand: [0.05, 0, -0.18, -0.24, -0.22, -0.2, -0.2, -0.2, -0.2], point: [8, 20, 80, 116, 120, 120, 120, 120, 120],
    nL: [1, 1, 1, 1, 0.9, 0.1, 0, 0, 0], nR: [1, 1, 1, 1, 0.6, 0, 0, 0, 0],
  })
  // Out of a bed: up, around to its edge (side), the feet down to the floor (drop), and from there onto the feet (rise).
  // To bed it is the same the other way round. The feet are counted from the hips here.
  const SITS = 0.64
  const BED = table([0, 0.1, 0.22, 0.34, 0.46, 0.56, SITS, 0.74, 0.86, 1], {
    y: [0.12, 0.12, 0.12, 0.125, 0.13, 0.132, 0.132, 0.132, 0.132, 0.132], lam: [-90, -80, -48, -20, -6, 0, 0, 0, 0, 0],
    lean: [0, 0, 4, 10, 9, 4, 3, 36, 27, 3], hunch: [0, 24, 34, 26, 16, 10, 9, 14, 10, 6], head: [0, 14, 20, 6, 2, 0, 0, -8, -6, 0],
    turn: [0, 0, 0.05, 0.34, 0.8, 1, 1, 1, 1, 1], side: [0, 0, 0.04, 0.26, 0.72, 0.98, 1, 1, 1, 1], foot: [0.833, 0.74, 0.52, 0.46, 0.44, 0.38, 0.36, 0.36, 0.36, 0.36],
    drop: [0, 0, 0, 0, 0.22, 0.86, 1, 1, 1, 1], rise: [0, 0, 0, 0, 0, 0, 0, 0.2, 0.75, 1], toe: [-62, -50, -20, -12, -10, -3, 0, 0, 0, 0],
    hand: [0.05, 0, -0.18, -0.2, -0.1, -0.02, 0, 0, 0, 0], point: [8, 20, 80, 90, 60, 40, 30, 30, 30, 30],
    nL: [1, 1, 1, 1, 1, 1, 0.9, 0.5, 0, 0], nR: [1, 1, 1, 1, 1, 1, 0.9, 0.5, 0, 0],
  })
  /** How high the ankle is when the foot stands on its heel with the toes up. */
  const heel = g => 0.085 * cos(g * DEG) + 0.0835 * sin(abs(g) * DEG)

  /** Some hundred points of a thing, in its own measure. */
  function dotsOf(g) {
    g.updateWorldMatrix(true, true)
    const inv = g.matrixWorld.clone().invert(), out = []
    shapes(g, o => {
      const p = o.isMesh && o.castShadow && o.geometry?.attributes.position
      if (p) for (let i = 0, n = Math.max(1, floor(p.count / 400)); i < p.count; i += n) out.push(new T.Vector3().fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).applyMatrix4(inv))
    })
    return out
  }

  /** One thing that is held at some time. */
  class Good {
    constructor(st, g) {
      this.st = st
      this.g = g
      this.steps = []
      this.grabs = []
      g.rotation.order = 'YXZ'
      if (!g.parent) st.scene.add(g)
      this.home = { p: g.position.clone(), r: g.rotation.clone() }
    }
    goHome() {
      this.g.position.copy(this.home.p)
      this.g.rotation.copy(this.home.r)
    }
    /** Where it lies when no hand is on it, with whatever moves it by itself at that time. */
    rest() {
      this.g.updateWorldMatrix(true, false)
      const p = new T.Vector3(), q = new T.Quaternion(), s = new T.Vector3()
      this.g.matrixWorld.decompose(p, q, s)
      return { p, q }
    }
    restAt(t) {
      this.goHome()
      const all = this.st.tracks.get(this.g)
      for (const k in all || {}) write(this.g, k, all[k].get(t))
      return this.rest()
    }
    /** Works out every grip once, in the order things happen. */
    settle() {
      if (this.ready) return
      this.ready = true
      this.before?.()
      this.how = gripOf(this.g, this.one)
      this.steps.sort((a, b) => a.at - b.at)
      this.grabs.sort((a, b) => a.at - b.at)
      for (const gr of this.grabs) (gr.who.freeFor(this, gr), gr.who.settleGrab(this, gr))
      this.goHome()
    }
    /** Position and turn at a moment. Steps blend from wherever the thing was, so it never jumps. */
    poseAt(t, base) {
      let P = base, held = false
      const all = this.steps.filter(s => t >= s.at), last = all.findLastIndex(s => t >= s.at + s.dur)
      for (const s of all.slice(max(0, last))) {
        const x = clamp((t - s.at) / s.dur)
        const Q = s.pose(t), stays = ['take', 'bring', 'give', 'got'].includes(s.kind)
        if (x >= 1) {
          // While it is carried it never sinks into what stands in front of somebody.
          P = { p: Q.p.clone(), q: Q.q.clone(), stands: Q.stands }
          if (stays && !Q.stands && s.at > -1.9) (P.p.y = max(P.p.y, this.over(Q.p, 0.5, smooth(0, 0.3, t - s.at))))
          held = stays && s.at > -1.9
          continue
        }
        const u = calm(x)
        const up = s.kind === 'put' ? calm((x - 0.24) / 0.76) : s.kind === 'take' ? calm(x * 1.3) : u
        const p = P.p.clone().lerp(Q.p, u)
        p.y = lerp(P.p.y, Q.p.y, up)
        // Over what stands in the way, not through it. A shelf above is not in the way.
        const cap = max(1.16, P.p.y + 0.06, Q.p.y + 0.06)
        if (s.kind !== 'tip' && s.kind !== 'lay' && s.kind !== 'meet') p.y = max(p.y, Q.stands ? -1e9 : this.over(p, x, (held ? 1 : smooth(0, 0.18, x)) * (stays ? 1 : smooth(1, 0.82, x)), cap))
        held = stays
        P = { p, q: P.q.clone().slerp(Q.q, s.kind === 'put' ? calm(x * 1.25) : this.how.kind === 'phone' && (s.kind === 'got' || s.kind === 'take') ? calm((x - 0.42) / 0.58) : u) }
      }
      return P
    }
    /** How high this thing has to be here to pass over tables and counters. Rises before the edge and sinks after it. */
    over(p, x, soft = smooth(0, 0.18, x) * smooth(1, 0.82, x), cap = 1.16) {
      if (soft <= 0) return -1e9
      const low = this.how.box.min.y * this.how.s
      const y = this.st.clearOf(p.x, p.y + low, p.z, max(this.how.size.x, this.how.size.z) * 0.5, this.g, cap)
      return y === null ? -1e9 : p.y + max(0, y - low + 0.03 - p.y) * soft
    }
    move(t, again = false) {
      if (!again) this.from = this.rest()
      this.now = this.poseAt(t, this.from)
      if (this.steps.length && t >= this.steps[0].at) this.place()
    }
    place() {
      const g = this.g, m = new T.Matrix4().compose(this.now.p, this.now.q, g.getWorldScale(new T.Vector3()))
      if (g.parent) m.premultiply(g.parent.matrixWorld.clone().invert())
      m.decompose(g.position, g.quaternion, new T.Vector3())
      g.updateMatrixWorld(true)
    }
  }

  /**
   * The hand on a thing: its turn and its wrist in the measure of the thing, and the fingers closed on it.
   * T is where the thumb points along the thing, z is where the palm looks. Both in the axes of the thing.
   */
  function fit(good, side, T0, z0, o) {
    const how = good.how, sT = how.s, sP = o.scale
    let X = T0.clone().normalize(), z = z0.clone().addScaledVector(X, -z0.dot(X)).normalize()
    // The hand leans a little on what it holds, so that the wrist stays straight.
    if (o.lean) X.applyAxisAngle(z, (side === 'L' ? -1 : 1) * o.lean * DEG)
    const y = side === 'L' ? X.clone().cross(z) : z.clone().cross(X)
    const c = (o.at ?? how.at).clone().multiplyScalar(sT)
    const pts = [], reach = 0.21 * sP
    const skin = skinOf(good.g, c, reach)
    for (let i = 0; i < skin.length; i += 3) {
      const a = skin[i] - c.x, b = skin[i + 1] - c.y, d = skin[i + 2] - c.z
      if (a * a + b * b + d * d > reach * reach) continue
      pts.push((a * X.x + b * X.y + d * X.z) / sP, (a * y.x + b * y.y + d * y.z) / sP, (a * z.x + b * z.y + d * z.z) / sP)
    }
    // Too many points only cost time.
    const keep = pts.length > 42000 ? Math.ceil(pts.length / 42000) : 1
    const P = []
    for (let i = 0; i < pts.length; i += 3 * keep) P.push(pts[i], pts[i + 1], pts[i + 2])
    for (const q of o.others ?? []) P.push(q)
    const kind = o.close
    let cx = o.cx ?? 0, cy, cz
    if (kind === 'flat') (cy = o.cy ?? 0.092), (cz = 0.0135 + (how.thin / sP) / 2)
    else if (kind === 'top') (cy = o.cy ?? 0.108), (cz = o.cz ?? 0.078)
    else {
      // The thing is pushed towards the palm until it touches.
      let r = 1
      for (let i = 0; i < P.length; i += 3) if (abs(P[i]) < 0.03 && abs(P[i + 1]) < 0.02) r = min(r, P[i + 2])
      r = r > 0.5 ? 0.02 : clamp(-r, 0.004, 0.09)
      cy = o.cy ?? lerp(0.09, 0.07, smooth(0.012, 0.045, r))
      let need = -1
      for (let i = 0; i < P.length; i += 3) {
        const h = palmAt(P[i] + cx, P[i + 1] + cy)
        if (h > 0) need = max(need, h - P[i + 2])
      }
      cz = need > -1 ? need + 0.0006 : 0.02 + r
    }
    const at = new Float32Array(P.length)
    for (let i = 0; i < P.length; i += 3) (at[i] = P[i] + cx), (at[i + 1] = P[i + 1] + cy), (at[i + 2] = P[i + 2] + cz)
    const { closed, missed, thumbGap } = closeOn(at, kind)
    const o0 = c.clone().addScaledVector(X, -cx * sP).addScaledVector(y, -cy * sP).addScaledVector(z, -cz * sP)
    return { q: quat(y.clone().cross(z), y, z), o: o0, X, y, z, closed, open: opened(closed, kind), kind, missed, thumbGap, hook: new T.Vector3(cx, cy, cz), at: (o.at ?? how.at).clone() }
  }
  /** The points of a closed hand in the measure of the thing, for the hand that comes to lie beside it. */
  function handOnThing(f, scale, how) {
    const h = skinOfHand(f.closed), out = []
    for (let i = 0; i < PALM.length; i++) for (let k = 0; k < 14; k++) {
      const [y, w, d, z] = PALM[i], a = (k / 14) * PI * 2
      h.push(cos(a) * w, y, sin(a) * d + z)
    }
    for (let i = 0; i < h.length; i += 3) {
      const v = f.o.clone().addScaledVector(f.X, h[i] * scale).addScaledVector(f.y, h[i + 1] * scale).addScaledVector(f.z, h[i + 2] * scale)
      out.push(v.x, v.y, v.z)
    }
    return out
  }
  /** The grip a hand has for good. What was picked up from low down is taken anew on the way up. */
  // The second grip is the one it is carried with. One that is only for reading (`back`) is undone before the thing goes on.
  const gripNow = k => (k.back ? k.f : k.f2 ?? k.f)
  /** Points in the measure of the thing, seen from a hand that sits at `at`. */
  function toHand(p, at, how, X0, z0, side, scale) {
    const X = X0.clone().normalize(), z = z0.clone().addScaledVector(X, -z0.dot(X)).normalize()
    const y = side === 'L' ? X.clone().cross(z) : z.clone().cross(X)
    const c = at.clone().multiplyScalar(how.s), out = []
    for (let i = 0; i < p.length; i += 3) {
      const a = p[i] - c.x, b = p[i + 1] - c.y, d = p[i + 2] - c.z
      out.push((a * X.x + b * X.y + d * X.z) / scale, (a * y.x + b * y.y + d * y.z) / scale, (a * z.x + b * z.y + d * z.z) / scale)
    }
    return out
  }

  const HAIRLINE = [[0, 0.5], [35, 0.47], [58, 0.3], [78, 0.1], [98, 0.08], [122, -0.3], [180, -0.5]]
  const hairline = (phi, low) => {
    let k = 0
    while (k < HAIRLINE.length - 2 && phi > HAIRLINE[k + 1][0]) k++
    const [a, b] = [HAIRLINE[k], HAIRLINE[k + 1]]
    const v = lerp(a[1], b[1], smooth(a[0], b[0], phi))
    return v < 0 ? (v * low) / -0.5 : v
  }
  // The shoulders from the collar down: how far below it, half the width, half the depth, how much the sides hang lower.
  const COLLAR = [[0, 0.0585, 0.056, 0.003], [0.0113, 0.074, 0.062, 0.01], [0.0254, 0.104, 0.072, 0.019], [0.0452, 0.143, 0.083, 0.0224], [0.0706, 0.176, 0.096, 0.0144], [0.1017, 0.187, 0.108, 0.0032], [0.1413, 0.183, 0.115, 0], [0.25, 0.178, 0.12, 0]]
  const SHOULDERS = y => {
    let k = 0
    while (k < COLLAR.length - 2 && y > COLLAR[k + 1][0]) k++
    const a = COLLAR[k], b = COLLAR[k + 1], f = clamp((y - a[0]) / (b[0] - a[0]))
    return [lerp(a[1], b[1], f), lerp(a[2], b[2], f), lerp(a[3], b[3], f)]
  }
  /**
   * Long hair, crown and length in one skin, down to a height. Above the ears a ring of points goes once around the head;
   * below them the part that lay over the forehead goes through the skull and becomes the inside of the curtain.
   * "over" is the outside of the hair on the skull.
   */
  function longHair(over, hem, color) {
    const nu = 84, up = 22, nv = up + 22, A = 0.6 * PI, e0 = 0.17, deep = 0.034
    const skin = new Skin([{ nu, nv, paint: () => [color, feel('hair')] }]), part = skin.parts[0]
    const bow = (x, e) => Math.sign(x) * abs(x) ** e
    const at = (a, e) => over(new T.Vector3(sin(a) * cos(e), sin(e), -cos(a) * cos(e)))
    const y0 = at(0, e0).y, rows = []
    for (let v = 0; v < nv; v++) {
      const x = (v - up) / (nv - up - 6)
      rows.push(v <= up ? 9 : x <= 1 ? lerp(y0, hem + 0.014, x) : hem + 0.014 * (1 - sin(((v - nv + 6) / 5) * PI / 2)))
    }
    const rest = []
    for (let u = 0; u < nu; u++) {
      const w = PI - ((u + 0.5) / nu) * PI * 2, side = bow(cos(w), 0.55), out = bow(sin(w), 0.55), a = w > 0 ? A * side : A - (w / PI) * (2 * PI - 2 * A), b = A * side
      for (let v = 0; v < nv; v++) {
        let p = at(a, lerp(1.565, e0, min(1, v / up)))
        let lift = 0
        if (v > up) {
          const y = rows[v], low = smooth(y0, y0 - 0.085, y), end = clamp((hem + 0.014 - y) / 0.014), q = at(b, e0), r = hypot(q.x, q.z)
          const grow = 0.013 * low - 0.013 * smooth(hem + 0.07, hem, y) + 0.0018 * low * sin(b * 12 + 3 * sin(y * 26)) + 0.007 * side * side * smooth(y0, y0 - 0.02, y)
          const thick = lerp(deep, 0.024, low), R = (r + grow - thick / 2 + (out * thick * sqrt(1 - end * end)) / 2) / r
          q.set(q.x * R, y, q.z * R)
          lift = low * low * (0.012 * side * side + 0.0025 * sin(b * 6 + 1))
          const x = w > 0 ? 1 : smooth(up, up + 4, v)
          p = p.lerp(q, x)
          lift *= x
        }
        rest.push([p.x, p.y + lift, p.z, out * sqrt(1 - clamp((v - nv + 6) / 5) ** 2)])
        skin.set(part, v, u, p.x, p.y + lift, p.z)
      }
    }
    skin.finish()
    skin.settle()
    return { skin, rest, rows, nu, nv, up, y0 }
  }
  function headMesh(o, skin) {
    const g = new T.Group()
    const S = col(skin)
    // The skull: an egg, narrower at the chin, flatter at the sides.
    const shape = (d, grow = 0) => {
      const y = d.y
      const jaw = y < 0 ? 1 + 0.07 * sin(PI * clamp(-y)) - 0.13 * smooth(0.3, 1, -y) : 1 - 0.03 * y
      const front = d.z > 0 ? 1 - 0.05 * smooth(0.2, 1, d.z) * (y > 0 ? 1 : 0.2) : 1
      return new T.Vector3(d.x * (0.0835 + grow) * jaw, d.y * (0.112 + grow) + (d.z > 0 && y < 0 ? -0.004 * d.z : 0), d.z * (0.0945 + grow) * lerp(jaw, 1, 0.35) * front)
    }
    const ballOf = (f, nu = 40, nv = 30) => {
      const s = new T.SphereGeometry(1, nu, nv)
      const p = s.attributes.position
      const d = new T.Vector3()
      for (let i = 0; i < p.count; i++) {
        d.fromBufferAttribute(p, i).normalize()
        const v = f(d)
        p.setXYZ(i, v.x, v.y, v.z)
      }
      const I = s.index.array, X_ = i => p.getX(i)
      for (let i = 0; i + 5 < I.length; i++) {
        // Two triangles of one square: (a, b, d) and (b, c, d).
        const [a, b, d, b2, c, d2] = I.slice(i, i + 6)
        if (b !== b2 || d !== d2) continue
        if (X_(a) + X_(b) + X_(c) + X_(d) < 0) (I[i + 2] = c), (I[i + 3] = a), (I[i + 4] = c), (I[i + 5] = d)
        i += 5
      }
      s.computeVertexNormals()
      // The seam at the back shares its normals.
      const n = s.attributes.normal
      for (let j = 0; j <= nv; j++) {
        const a = j * (nu + 1), b = a + nu
        const x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = hypot(x, y, z) || 1
        n.setXYZ(a, x / l, y / l, z / l)
        n.setXYZ(b, x / l, y / l, z / l)
      }
      return s
    }
    const blush = S.clone().lerp(new T.Color('#c8503c'), 0.22)
    const m = new Model({ color: S, mat: 'skin' })
    m.add(ballOf(d => shape(d)), { tint: (v, c) => { const k = exp(-(((abs(v.x) - 0.045) / 0.02) ** 2) - ((v.y + 0.03) / 0.018) ** 2) * (v.z > 0.04 ? 0.8 : 0); return k > 0.02 ? c.clone().lerp(blush, k) : c } })
    // How far forward the face is at a spot on it.
    const face = (x, y) => {
      const d = new T.Vector3(x / 0.0835, y / 0.112, 0.7).normalize()
      let p = shape(d)
      for (let k = 0; k < 12; k++) {
        d.set(d.x + (x - p.x) / 0.0835, d.y + (y - p.y) / 0.112, d.z)
        d.z = sqrt(max(0.02, 1 - d.x * d.x - d.y * d.y))
        d.normalize()
        p = shape(d)
      }
      return p.z
    }
    m.ball(0.0135, { at: [0, -0.0155, face(0, -0.0155) + 0.001], size: [0.88, 1.18, 0.95], detail: 0.7 })
    for (const s of [-1, 1]) m.ball(0.02, { at: [s * 0.083, -0.008, -0.004], size: [0.42, 1.15, 0.8], rot: [0, s * 14, 0], detail: 0.6 })
    // Hair is a second skin that rises out of the skull behind the hairline.
    const kind = o.hair ?? 'short'
    const hc = col(o.hairColor ?? '#2c2019')
    const rnd = Kit.random(o.seed ?? 5)
    const lumps = Array.from({ length: 130 }, () => new T.Vector3(rnd() * 2 - 1, rnd() * 1.4 - 0.3, rnd() * 2 - 1).normalize())
    const hood = kind === 'hood' || kind === 'beanie' || kind === 'cap'
    if (kind !== 'bald') {
      const thick = { short: 0.013, crop: 0.006, long: 0.016, bob: 0.018, bun: 0.01, curly: 0.022, side: 0.017, tail: 0.011 }[kind] ?? 0.008
      const over = d => {
        // Above this height there is hair: high on the forehead, over the ears, low at the neck.
        const phi = atan2(abs(d.x), d.z) / DEG
        const low = kind === 'long' || kind === 'bob' ? -0.8 : -0.5
        const line = hairline(phi, low) + (kind === 'side' ? 0.1 * smooth(-0.5, 0.7, d.x) * smooth(80, 30, phi) : 0) - (kind === 'long' || kind === 'bob' ? 0.2 * smooth(56, 70, phi) * smooth(110, 90, phi) : 0)
        const k = smooth(-0.02, 0.06, d.y - line)
        let g_ = thick * (0.55 + 0.75 * max(0, d.y) ** 1.5) * k - 0.007 * (1 - k)
        if (kind === 'short' || kind === 'crop') g_ += (kind === 'short' ? 0.013 : 0.003) * k * exp(-((d.y - 0.78) ** 2) / 0.09) * smooth(-0.3, 0.6, d.z)
        if (kind === 'curly' && k > 0) for (const q of lumps) g_ += 0.013 * exp(-(1 - d.dot(q)) * 75) * k
        else if (k > 0) g_ += 0.0022 * k * sin(d.x * 21 + d.z * 13 + (kind === 'side' ? d.y * 16 : 0))
        if (kind === 'side') g_ += 0.012 * k * smooth(0.1, 0.9, d.z) * smooth(-0.8, 0.5, d.x)
        return shape(d, g_)
      }
      if (kind === 'long' || kind === 'bob') g.add((g.userData.fall = longHair(over, kind === 'long' ? -0.168 : -0.1, hc)).skin.mesh)
      else m.add(ballOf(over, 56, 40), { color: hc, mat: 'hair' })
      if (kind === 'bun') m.ball(0.042, { at: [0, 0.085, -0.082], color: hc, mat: 'hair' }).ring(0.026, 0.006, { at: [0, 0.066, -0.062], rot: [-45, 0, 0], color: 'accent', mat: 'fabric' })
      if (kind === 'tail') m.tube([[0, 0.05, -0.085], [0, 0.045, -0.135], [0.004, -0.02, -0.15], [0, -0.1, -0.135], [0.004, -0.15, -0.12]], u => 0.012 + 0.02 * sin(min(1, u * 1.25) * PI * 0.8), { color: hc, mat: 'hair' })
    }
    if (kind === 'cap' || o.cap) {
      const c = o.capColor ?? 'accent'
      m.add(ballOf(d => shape(d, -0.006 + 0.02 * smooth(0.3, 0.36, d.y + d.z * 0.02)), 56, 44), { color: c, mat: 'fabric' })
      m.slab([[-0.07, 0], [0.07, 0], [0.062, 0.05], [0.03, 0.078], [-0.03, 0.078], [-0.062, 0.05]], 0.007, { at: [0, 0.05, 0.076], rot: [100, 0, 0], round: 0.03, bevel: 0.003, color: Kit.shade(c, -0.15), mat: 'fabric' })
      m.ball(0.008, { at: [0, 0.127, 0], color: c, mat: 'fabric', detail: 0.4 })
    }
    if (kind === 'beanie') {
      const c = o.capColor ?? 'accent'
      m.add(ballOf(d => shape(d, d.y > 0.3 ? 0.019 + 0.012 * smooth(0.5, 1, d.y) + 0.0016 * sin(atan2(d.x, d.z) * 34) : -0.01), 90, 36), { color: c, mat: 'fabric' })
      m.ring(0.0975, 0.0125, { at: [0, 0.044, -0.002], rot: [90, 0, 0], size: [0.92, 1.03, 1.5], color: Kit.shade(c, -0.12), mat: 'fabric' })
    }
    if (o.glasses) for (const s of [-1, 1]) m.ring(0.021, 0.0026, { at: [s * 0.034, 0.012, 0.094], rot: [0, s * 12, 0], color: 'black', mat: 'gloss' })
    if (o.glasses) m.tube([[-0.013, 0.014, 0.098], [0, 0.017, 0.1], [0.013, 0.014, 0.098]], 0.0024, { color: 'black', mat: 'gloss' })
    if (o.beard) {
      // Down the cheek, in front of the ear up into the hair, and along the jaw at the back.
      const beard = d => {
        const f = smooth(0.35, 0.95, d.z), top = -0.09 - 0.42 * f + (kind === 'bald' ? 0.13 : 0.36) * smooth(0.44, 0.2, d.z), back = 0.09 - 0.3 * smooth(-0.3, -0.9, d.y)
        const k = smooth(-0.09, 0.09, top - d.y) * smooth(-0.09, 0.09, d.z - back)
        return shape(d, -0.003 + 0.0085 * k + 0.0007 * k * sin(atan2(d.x, d.z) * 30))
      }
      m.add(ballOf(beard, 152, 104), { color: Kit.shade(`#${hc.getHexString()}`, 0.05), mat: 'hair' })
    }
    g.add(m.mesh())
    // The parts of the face that move.
    const eye = s => {
      const e = new Model()
      e.ball(0.0115, { color: '#0e0d10', mat: 'gloss', size: [0.86, 1.18, 0.55], detail: 0.7 })
      // Not brighter than paper, or a head that turns draws a dotted white line.
      e.ball(0.0033, { at: [0.0034, 0.0054, 0.0044], size: [1, 1, 0.3], color: '#ffffff', mat: 'glow', glow: 0.62, detail: 0.5 })
      const x = e.mesh()
      x.position.set(s * 0.0335, 0.012, face(0.0335, 0.012) - 0.0012)
      x.rotation.y = s * 0.32
      x.castShadow = false
      g.add(x)
      return x
    }
    const lid = s => {
      const x = new Model().tube([[-0.0115, 0, 0], [0, -0.0038, 0.003], [0.0115, 0, 0]], 0.0021, { color: '#1a1416', mat: 'matte', n: 8, steps: 8 }).mesh()
      x.position.set(s * 0.0335, 0.0095, face(0.0335, 0.0095) + 0.0006)
      x.rotation.y = s * 0.32
      g.add(x)
      return x
    }
    const brow = s => {
      const x = new Model().tube([[-0.0145, -0.001, -0.001], [0, 0.0024, 0.001], [0.0145, -0.001, -0.003]], 0.0033, { color: Kit.shade(`#${hc.getHexString()}`, -0.1), mat: 'hair', n: 8, steps: 8 }).mesh()
      x.position.set(s * 0.034, 0.038, face(0.034, 0.038) + 0.0012)
      x.rotation.order = 'YXZ'
      x.rotation.y = s * 0.3
      g.add(x)
      return x
    }
    const M = { eyes: [eye(1), eye(-1)], lids: [lid(1), lid(-1)], brows: [brow(1), brow(-1)] }
    // On dark skin the mouth is darker too, or it would not be seen.
    const deep = smooth(0.2, 0.09, S.r * 0.3 + S.g * 0.59 + S.b * 0.11)
    M.mouth = new Skin([{ nu: 8, nv: 17, paint: () => [mix('#5a231f', '#170504', deep), feel('matte')] }])
    M.gap = new Model().ball(1, { color: mix('#3a0f12', '#0b0203', deep), mat: 'matte', detail: 0.6 }).mesh()
    M.gap.position.set(0, -0.05, face(0, -0.052) - 0.0045)
    M.teeth = new Model().ball(1, { color: '#f4efe6', mat: 'gloss', detail: 0.5 }).mesh()
    g.add(M.teeth)
    M.face = Array.from({ length: 9 }, (_, a) => Array.from({ length: 9 }, (_, b) => face((a / 8) * 0.036, -0.036 - (b / 8) * 0.034)))
    g.add(M.mouth.mesh, M.gap)
    M.fall = g.userData.fall
    g.userData = M
    return g
  }
  function onFace(F, x, y) {
    const a = clamp((x / 0.036) * 8, 0, 7.999), b = clamp(((-0.036 - y) / 0.034) * 8, 0, 7.999)
    const i = floor(a), j = floor(b)
    return lerp(lerp(F[i][j], F[i + 1][j], a - i), lerp(F[i][j + 1], F[i + 1][j + 1], a - i), b - j)
  }
  function moveFace(g, f, t, seed) {
    const M = g.userData
    // Blinks: short, at uneven moments, never in time with anything.
    const beat = 3.1 + (seed % 5) * 0.23
    const b = (t + seed * 1.7) % beat
    const blink = 1 - (b < 0.17 ? sin((b / 0.17) * PI) : 0)
    const e = f.eyes * blink
    M.eyes.forEach(x => {
      x.visible = e > 0.12
      x.scale.set(1 + max(0, f.eyes - 1) * 0.25, clamp(e, 0.05, 1.4), 1)
    })
    M.lids.forEach(x => {
      x.visible = e <= 0.12
      x.scale.y = f.smile > 0.7 ? -1.6 : 1
    })
    M.brows.forEach((x, k) => {
      const s = k ? -1 : 1
      x.rotation.z = -s * f.brow * 0.38
      x.position.y = 0.0375 + max(0, f.eyes - 1) * 0.014 + abs(f.brow) * 0.002 - (f.brow < 0 ? 0.004 : 0)
    })
    const w = 0.0205 + 0.007 * max(0, f.smile) - 0.006 * f.open
    const up = f.smile * 0.0105
    const p = M.mouth.parts[0]
    const y0 = -0.0505
    const open = f.open
    for (let v = 0; v < 17; v++) {
      const s = (v / 16) * 2 - 1
      const x = s * w
      const y = y0 + up * s * s - up * 0.35 + open * 0.004
      const z = onFace(M.face, abs(x), y) + 0.0004
      const r = 0.0027 * (1 - 0.55 * abs(s) ** 3)
      for (let u = 0; u < 8; u++) M.mouth.set(p, v, u, x, y + r * cos((u / 8) * PI * 2), z + r * sin((u / 8) * PI * 2))
    }
    M.mouth.finish()
    M.mouth.mesh.visible = open < 0.25
    M.gap.visible = open >= 0.08
    M.gap.scale.set(w * 0.82, 0.0045 + 0.014 * open, 0.0085)
    M.gap.position.y = y0 - 0.002 - open * 0.004 + (f.smile > 0.3 ? 0.002 : 0)
    M.teeth.visible = open > 0.3 && f.smile > 0.2
    M.teeth.scale.set(w * 0.6, 0.0052, 0.004)
    M.teeth.position.set(0, M.gap.position.y + 0.0045 + 0.0085 * open, M.gap.position.z + 0.0062)
  }

  // ---- lifting a barbell
  // The body leads and the bar goes with it: how far a lift is (0 to 1) gives the numbers of the body, those give the
  // place of the bar, and the hands stay closed around it. All in the measure of the body, from the side: y up, z ahead.
  /** A spot on the back or the chest: f is how far up the spine, out is towards the front, up is along the spine. */
  function backAt(S, f, out = 0, up = 0) {
    const turn = k => (S.tilt + S.lean * smooth(0, 0.7, k / 12) + S.hunch * smooth(0.35, 1, k / 12)) * DEG
    const x = f * 12, i = min(11, floor(x)), q = lerp(turn(i), turn(i + 1), x - i)
    let y = S.hy, z = S.hz
    for (let k = 0; k <= i; k++) (y += cos(turn(k)) * 0.0471 * (k < i ? 1 : x - i)), (z += sin(turn(k)) * 0.0471 * (k < i ? 1 : x - i))
    return { y: y + up * cos(q) - out * sin(q), z: z + up * sin(q) + out * cos(q) }
  }
  const shoulderAt = S => backAt(S, 0.835, -0.004, -0.034 + (S.shrug || 0))
  /** The left leg for these numbers: hip, knee and ankle. */
  function legAt(S, w = 1) {
    const q = S.tilt * DEG, kn = S.knee * DEG
    const A = new T.Vector3(0.082 * w, S.hy - 0.055 * cos(q), S.hz - 0.055 * sin(q)), C = new T.Vector3(S.fLx, S.fLy, S.fLz)
    return { A, K: bend(A, C, 0.4, 0.385, new T.Vector3(sin(kn), 0.12, cos(kn))), C }
  }
  /** How far forward the legs and the belly come at a height: a bar has to stay in front of that. */
  function frontAt(S, y, M) {
    const { A, K, C } = legAt(S, M.w)
    // The farthest of many round slices, softly, so that a bar that passes the knees does not jerk.
    let sum = 0
    const far = z => { sum += exp(z / 0.004) }
    const ball = (py, pz, r) => { const d = r * r - (y - py) ** 2; if (d > 0) far(pz + sqrt(d) - 0.007) }
    for (let k = 0; k <= 40; k++) {
      const u = k / 40
      ball(lerp(A.y, K.y, u), lerp(A.z, K.z, u), u < 0.4 ? lerp(0.092 * M.w, 0.087 * M.w, u / 0.4) : lerp(0.087 * M.w, 0.069, min(1, (u - 0.4) / 0.48)))
      ball(lerp(K.y, C.y, u), lerp(K.z, C.z, u), lerp(0.068, 0.056, u))
      const p = backAt(S, lerp(-0.1, 0.9, u), 0.116 * M.w * M.fat + 0.006)
      far(p.z - 1.2 * max(0, abs(p.y - y) - 0.02))
    }
    return 0.004 * log(sum)
  }
  const straight = (a, more) => ({ side: 0, twist: 0, hipTurn: 0, hx: 0, shrug: 0, tilt: a * 0.86, lean: a * 0.14, hunch: 0, ...both({ rB: 0, tB: 0, fBy: 0.085, fBz: 0, gB: 0, ...more }) })
  /** How somebody stands over a bar that lies on the floor: the back straight, the shins at the bar, the arms long. */
  function overBar(M) {
    let best = null
    for (let a = 40; a <= 78; a += 1.5) for (let z = 0.09; z < 0.27; z += 0.006) {
      const S = { ...straight(a, { fBx: 0.1, oB: 9, knee: 5 }), hy: 0, hz: 0 }, o = shoulderAt(S)
      S.hy = M.low + sqrt(M.long ** 2 - M.wide ** 2 - 0.0004) - o.y
      S.hz = z + 0.02 - o.z
      const { A, K, C } = legAt(S, M.w), gap = z - M.r - frontAt(S, M.low, M)
      if (A.distanceTo(C) > 0.76 || gap < 0.001) continue
      const cost = ((a - 57) / 14) ** 2 + (gap / 0.02) ** 2 + ((A.y - K.y - 0.12) / 0.08) ** 2 + ((z - 0.13) / 0.04) ** 2
      if (!best || cost < best.cost) best = { cost, a, hy: S.hy, hz: S.hz, z }
    }
    return best ?? { a: 60, hy: 0.6, hz: -0.25, z: 0.13 }
  }
  // a and b: the faces at both ends. grip: how far out the hands are. bent: the wrist, bent back so that the bar lies over the arm.
  const LIFTS = {
    overhead: { a: 'rack', b: 'lift', grip: 0.27, bent: 8 }, deadlift: { a: 'dead', b: 'hang', grip: 0.285, bent: 0 },
    curl: { a: 'hang', b: 'curl', grip: 0.235, bent: -4, under: true }, bench: { a: 'bench', b: 'bench', grip: 0.32, bent: 8 },
    squat: { a: 'rack', b: 'squat', grip: 0.31, bent: 0, back: true },
  }
  const HOOK = 0.068, FISTS = new Map()
  /** A tight fist around a round bar of this radius: where the bar crosses the palm, and the angles of the hand. Every finger lies on the bar, the thumb comes around from the other side. */
  function fistOn(r) {
    const key = r.toFixed(4)
    if (FISTS.has(key)) return FISTS.get(key)
    const h = new T.Vector3(0, HOOK, 0)
    for (let x = -0.03; x <= 0.031; x += 0.01) for (let q = -1.5; q <= 1.5; q += 0.1) h.z = max(h.z, palmAt(x, HOOK + r * sin(q)) + r * cos(q) + 0.0006)
    const a = [3, 0, 0, 0, 1, 0, 0, 0, -1, 0, 0, 0, -4, 0, 0, 0, 0, 0, 0, 0, 0, 0], bones = []
    // Bone against bar, seen along the bar; bone against bone.
    const toBar = (p, q) => { const y = q.y - p.y, z = q.z - p.z, u = clamp(((h.y - p.y) * y + (h.z - p.z) * z) / (y * y + z * z || 1)); return sqrt((p.y + y * u - h.y) ** 2 + (p.z + z * u - h.z) ** 2) - r }
    const apart = (p, q, c, d) => { let m = 1; for (let i = 0; i <= 1; i += 0.25) for (let j = 0; j <= 1; j += 0.25) m = min(m, (lerp(p.x, q.x, i) - lerp(c.x, d.x, j)) ** 2 + (lerp(p.y, q.y, i) - lerp(c.y, d.y, j)) ** 2 + (lerp(p.z, q.z, i) - lerp(c.z, d.z, j)) ** 2); return sqrt(m) }
    for (let k = 0; k < 4; k++) {
      for (let j = 0; j < 3; j++) {
        let best = null
        for (let g = j ? 4 : 0; g <= [92, 108, 72][j]; g += 2) {
          a[k * 4 + 1 + j] = g
          const p = jointsOf(a, k), gap = toBar(p[j], p[j + 1]) - thick(k, j) + 0.001
          const palm = p[j + 1].y < 0.1 && j ? p[j + 1].z - 0.0165 - thick(k, j) * 0.8 : 1
          if (palm < 0 && best) break
          // As far as it goes without going into the bar.
          const cost = gap < 0 ? 1 - gap * 100 : 1 - g / 1000
          if (!best || cost <= best.cost) best = { g, cost }
          else if (gap < 0 && best.cost < 1) break
        }
        a[k * 4 + 1 + j] = best.g
      }
      const p = jointsOf(a, k)
      for (let j = 0; j < 3; j++) bones.push([p[j], p[j + 1], thick(k, j)])
    }
    let best = null
    for (const out of [20, 10, 0, 30]) for (let l0 = 84; l0 >= 36; l0 -= 8) for (let b1 = 4; b1 <= 58; b1 += 6) for (let b2 = 8; b2 <= 64; b2 += 8) {
      const l = [l0, l0 - b1, l0 - b1 - b2]
      for (let j = 0; j < 3; j++) (a[16 + j * 2] = out * (1 - 0.35 * j)), (a[17 + j * 2] = l[j])
      const p = jointsOf(a, 4)
      let cost = 0.00006 * (abs(out - 14) + 0.2 * abs(b1 - 30) + 0.2 * abs(b2 - 25))
      for (const j of [2, 1, 0]) {
        if (best && cost > best.cost) break
        let gap = toBar(p[j], p[j + 1]) - thick(4, j)
        if (gap < 0) cost -= gap * 12
        if (j) for (const [c, d, w] of bones.slice(0, 6)) { const q = apart(p[j], p[j + 1], c, d) - w - thick(4, j); if (q < 0) cost -= q * 12; gap = min(gap, q) }
        if (j) cost += max(0, gap) * (j === 2 ? 1.4 : 0.8)
      }
      if (!best || cost < best.cost) best = { cost, a: [...a] }
    }
    const fist = { hook: h, closed: best.a }
    FISTS.set(key, fist)
    return fist
  }

  class Person extends T.Group {
    constructor(st, o = {}) {
      super()
      this.st = st
      this.isPerson = true
      const skinTone = o.skin ?? 'skin2'
      const top = o.top ?? 'accent', bottom = o.bottom ?? 'denim', shoes = o.shoes ?? 'white'
      const wear = o.wear ?? 'hoodie'
      const sk = col(skinTone), tc = col(top), bc = col(bottom)
      const skin = feel('skin'), cloth = feel('fabric')
      const dark = c => c.clone().multiplyScalar(0.72)
      this.o = { ...o, wear, skin: skinTone }
      this.seed = o.seed ?? st.people.length + 1
      this.fit = wear === 'hoodie' || wear === 'jacket' ? 1.13 : 1
      const short = wear === 'tee' || wear === 'tank'
      const sleeve = wear === 'tank' ? 0 : 0.44
      const cuff = wear === 'hoodie' ? 0.955 : 2
      this.short = short
      this.sleeve = sleeve
      const shorts = o.shorts
      const armPaint = v => (short ? (v < sleeve ? [tc, cloth] : [sk, skin]) : v > cuff ? [dark(tc), cloth] : v > 0.985 ? [sk, skin] : [tc, cloth])
      const bones = wear === 'tank' ? 48 : short ? 38 : 30
      const trousers = feel(o.bottom === undefined || /denim|jeans/.test(o.bottom) ? 'denim' : 'fabric')
      const legPaint = v => (shorts ? (v < 0.5 ? [bc, trousers] : v > 0.9 ? [col('white'), cloth] : [sk, skin]) : v > 0.975 ? [dark(bc), trousers] : [bc, trousers])
      const P = {
        top: { nu: 32, nv: 18, paint: v => (v < 0.09 && wear === 'hoodie' ? [dark(tc), cloth] : v > 0.985 ? [dark(tc), cloth] : [tc, cloth]) },
        hip: { nu: 32, nv: 8, paint: () => [bc, trousers] },
        neck: { nu: NU, nv: 6, paint: () => [sk, skin] },
        aL: { nu: NU, nv: bones, paint: armPaint }, aR: { nu: NU, nv: bones, paint: armPaint },
        lL: { nu: NU, nv: 28, paint: legPaint }, lR: { nu: NU, nv: 28, paint: legPaint },
      }
      // A tank top leaves the round of the shoulder bare and ends around it in a narrow hem.
      if (wear === 'tank') for (const k of ['L', 'R']) (P[`s${k}`] = { nu: NU, nv: 12, paint: () => [sk, skin] }), (P[`h${k}`] = { nu: 8, nv: 29, paint: () => [tc.clone().multiplyScalar(0.84), cloth] })
      this.p = P
      this.skin = new Skin(Object.values(P))
      this.body = new T.Group()
      this.body.add(this.skin.mesh)
      this.add(this.body)
      this.head = headMesh({ seed: this.seed, ...o }, skinTone)
      this.body.add(this.head)
      this.hands = ['L', 'R'].map(k => {
        const m = new T.Mesh(handFor(curled(0.4), skinTone), mats().solid)
        m.castShadow = m.receiveShadow = true
        m.matrixAutoUpdate = false
        this.body.add(m)
        m.userData = { holder: { matrix: new T.Matrix4() } }
        return m
      })
      this.feet = ['L', 'R'].map(() => {
        const s = new Model({ color: shoes, mat: 'leather' })
        const out = (y, a, b, z, sq) => ringY(y, a, b, { n: 26, z, square: sq ?? 2.6 })
        s.loft([out(-0.085, 0.041, 0.128, 0.052, 3), out(-0.081, 0.0445, 0.134, 0.052, 3), out(-0.062, 0.0445, 0.134, 0.052, 3), out(-0.058, 0.042, 0.13, 0.052, 3)], { color: o.sole ?? '#e9e6df', mat: 'rubber' })
        s.loft([out(-0.06, 0.0405, 0.127, 0.051), out(-0.045, 0.0405, 0.122, 0.047), out(-0.028, 0.0385, 0.108, 0.035), out(-0.008, 0.037, 0.082, 0.012), out(0.014, 0.037, 0.056, -0.012), out(0.036, 0.038, 0.049, -0.016), out(0.044, 0.034, 0.045, -0.016)])
        for (let k = 0; k < 3; k++) s.tube([[-0.017, -0.019 + k * 0.014, 0.098 - k * 0.021], [0, -0.012 + k * 0.0145, 0.1 - k * 0.021], [0.017, -0.019 + k * 0.014, 0.098 - k * 0.021]], 0.0034, { color: '#d8d4cb', mat: 'fabric', n: 6, steps: 5 })
        const m = s.mesh()
        this.body.add(m)
        return m
      })
      if (wear === 'hoodie') {
        const h = new Model({ color: Kit.shade(`#${tc.getHexString()}`, -0.06), mat: 'fabric' })
        // The hood lies folded behind the neck.
        h.loft(Array.from({ length: 26 }, (_, i) => {
          const a = (i / 26) * PI * 2
          const back = (1 - cos(a)) / 2
          const R = 0.06 + 0.026 * back, r = 0.016 + 0.03 * back
          const cx = sin(a) * R, cz = cos(a) * R - 0.012 - 0.018 * back, cy = -0.038 + 0.004 * back
          return Array.from({ length: 14 }, (_, j) => {
            const b = -(j / 14) * PI * 2
            const rr = r * cos(b)
            return [cx + sin(a) * rr, cy + r * sin(b) * 0.9 - back * 0.012, cz + cos(a) * rr]
          })
        }).concat([]), { closeA: false, closeB: false })
        this.hood = h.mesh()
        // Close the ring of the hood.
        this.hood.geometry = closeRing(this.hood.geometry, 26, 14)
        this.body.add(this.hood)
        const pocket = new Model({ color: Kit.shade(`#${tc.getHexString()}`, -0.04), mat: 'fabric' })
        pocket.slab([[-0.1, -0.055], [0.1, -0.055], [0.1, 0.0], [0.062, 0.05], [-0.062, 0.05], [-0.1, 0.0]], 0.014, { round: 0.015, bevel: 0.006 })
        this.pocket = pocket.mesh()
        this.body.add(this.pocket)
      }
      // Numbers of the pose now, each with its own history.
      this.pose0 = { ...(POSES[o.pose || 'stand'] || BASE), ...(FACES[o.face] || {}) }
      this.num = {}
      for (const k in BASE) this.num[k] = new Track(this.pose0[k])
      this.last = { ...this.pose0 }
      this.moves = []
      this.bends = []
      this.ups = [{ at: -1, dur: 0.001, sit: this.pose0.sit || 0, name: o.pose || 'stand' }]
      this.getups = []
      this.steps = []
      this.sips = []
      this.lies = []
      this.reaches = []
      this.talks = []
      this.looks = []
      this.scale.setScalar((o.height ?? 1.74) / 1.72)
      st.people.push(this)
    }
    /** Change to a pose (see the list) or to your own numbers. */
    pose(name, at = 0, dur = 0.7, more = {}, e = 'power2.inOut') {
      if (name && typeof name === 'object') (more = name), (name = null)
      const face = ['smile', 'open', 'eyes', 'brow', 'frown']
      if (name && !POSES[name]) return this
      if (name === 'jump' && at >= 0) return this.hop(at, dur, more)
      const low = GESTURES.has(name) ? this.lowAt(at) : null
      const full = name ? { ...(low ? gestureIn(low, name) : POSES[name]) } : {}
      for (const k of face) if (name && this.faced) delete full[k]
      // Own numbers for an arm: then it goes by them and not to the spot of the pose.
      for (const k of 'LR') if (['x', 'y', 'z'].some(c => `a${k}${c}` in both(more))) full[`own${k}`] = 1
      const want = { ...full, ...both(more) }
      this.atWheel(name, at, dur)
      if (name && !want.lay !== !this.last.lay && dur > 0.01 && at + dur > 0 && !this.parent?.rise) return this.lieDown(want, at, dur, face, e)
      // Where the seat is, is found out later; standing up only lets go of it.
      for (const k of SEATED) if (!(k in more)) delete want[k]
      if ('sit' in want) this.ups.push({ at, dur, sit: want.sit, name: low ?? name, e })
      for (const [k, v] of Object.entries(want)) {
        if (!(k in this.num) || (this.last[k] === v && !name)) continue
        this.num[k].to(v, at, dur, e)
        this.last[k] = v
      }
      return this
    }
    /** Jumps for joy: down into the knees, up, and back on both feet, cheering. A long time is filled with several jumps. */
    hop(at, dur, more) {
      if (this.lowAt(at)) (this.pose('stand', at, 0.65), (at += 0.7))
      for (let n = max(1, Math.round(dur / 1.05)); n > 0; n--, at += 0.88) {
        this.pose('cheer', at, 0.2, { ...more, hy: 0.79, hz: -0.05, lean: 13, hunch: 4, headP: -8, aBx: 0.17, aBy: -0.38, aBz: -0.1, eB: 20 }, 'power1.inOut')
        this.pose('air', at + 0.2, 0.25, more, 'power1.out')
        this.pose('cheer', at + 0.45, 0.23, { ...more, hy: 0.81, hz: -0.04, lean: 8 }, 'power1.in')
        this.pose('cheer', at + 0.68, 0.34, more)
      }
      return this
    }
    /** Arms that are up or on the body come down, because the hands have something to do now. */
    armsDown(at) {
      const N = this.num, what = ['crossing', 'thinking', 'hiding', 'palming', 'waving']
      if (max(N.aLy.get(at), N.aRy.get(at)) < -0.2 && !what.some(k => N[k].get(at) > 0.1)) return
      const calm_ = POSES[this.lowAt(at) ?? 'stand']
      for (const k of 'LR') for (const c of ['ax', 'ay', 'az', 'e', 'c', 'p', 'i', 'own']) { const n = c[0] === 'a' ? `a${k}${c[1]}` : `${c}${k}`; if (N[n]) N[n].to(calm_[n] ?? 0, at, 0.4) }
      for (const k of [...what, 'shrug']) N[k]?.to(0, at, 0.4)
    }
    /** The low pose somebody is in at a moment, if any. */
    lowAt(at) {
      const u = this.ups.filter(q => q.at <= at + 1e-6).sort((a, b) => a.at - b.at).pop()
      return u && LOW.has(u.name) && !this.moves.some(m => m.to && m.at >= u.at && m.at < at) ? u.name : null
    }
    face(name, at = 0, dur = 0.3) {
      this.faced = true
      for (const [k, v] of Object.entries({ frown: 0, ...(FACES[name] || FACES.neutral) })) this.num[k].to(v, at, dur, 'power2.out')
      return this
    }
    /** How far to the side the thing or person is that is looked at, in degrees. Things in a hand do not count. */
    lookTurn(t, p, r) {
      let a = 0
      for (const l of this.looks) {
        if (t < l.at) break
        const q = l.target, far = q && !this.st.goods.has(q) && !this.parent
        const w = !far ? null : q.isPerson ? q.spotAt(t).at : vec(q)
        const b = w ? turnTo(0, atan2(w.x - p.x, w.z - p.z) - r, 1) / DEG : 0
        a = lerp(a, clamp(b, -75, 75) * (1 - smooth(105, 150, abs(b))), smooth(l.at, l.at + l.dur * 1.3, t))
      }
      return a
    }
    /** How much this person is drinking at a moment. */
    sipping(t) {
      let x = 0
      for (const q of this.sips) x = max(x, smooth(q.at, q.at + q.dur * 0.75, t) * (1 - smooth(q.until + 0.05, q.until + 0.5, t)))
      return x
    }
    /** Turns the head: 'up', 'down', 'left', 'right', 'ahead', or towards a point or thing. */
    look(where, at = 0, dur = 0.5) {
      const d = { up: { headP: -26 }, down: { headP: 26 }, left: { headY: 45 }, right: { headY: -45 }, ahead: { headP: 0, headY: 0 } }[where]
      if (d) {
        this.looks.push({ at, dur, target: null })
        this.looks.sort((a, b) => a.at - b.at)
        return this.pose(d, at, dur)
      }
      this.looks.push({ at, dur, target: where })
      this.looks.sort((a, b) => a.at - b.at)
      return this
    }
    /** Walks in a straight line to a spot. Turns to face it. Returns when it arrives. */
    walk(to, at = 0, dur = 2, o = {}) {
      ;[at, dur] = this.onFeet(at, dur)
      this.moves.push({ to: vec(to), at, dur, run: !!o.run, back: !!o.back, turn: o.turn, late: o.late, flow: o.flow })
      this.moves.sort((a, b) => a.at - b.at)
      this.there = at + dur
      return this
    }
    /** `const t = p.walk(...)` still counts as the moment they are there. */
    valueOf() { return this.there ?? 0 }
    run(to, at, dur, o = {}) { return this.walk(to, at, dur, { ...o, run: true }) }
    /** Turns to a direction and is done at a moment. The further, the longer it takes. */
    face_(r, done, from = 0) {
      const now = this.spotAt(done).r, a = abs(atan2(sin(r - now), cos(r - now))), dur = clamp(0.24 + 0.28 * a, 0.36, 1.1), at = max(from, done - dur)
      return this.turn(r / DEG, at, max(0.3, done - at))
    }
    turn(deg, at = 0, dur = 0.5) {
      this.moves.push({ turnOnly: deg, at, dur })
      this.moves.sort((a, b) => a.at - b.at)
      return this
    }
    /** Puts a hand on a point or a thing and keeps it there. side: 'L', 'R' or 'both'. */
    reach(side, target, at = 0, dur = 0.5, o = {}) {
      const good = target?.isObject3D && !target.isPerson && this.st.goods.get(target), own = good && this.holding(good, at + dur)
      if (own?.length === 1 && side !== 'both' && own[0].s !== side) {
        // The second hand on something they hold is a real grip.
        good.grabs.push({ who: this, s: side, at: at + dur, dur: max(0.45, dur), until: o.until ?? 1e9, way: 'also', from: own, o })
        return this
      }
      for (const s of side === 'both' ? ['L', 'R'] : [side]) this.reaches.push({ s, target, at, dur, until: o.until ?? 1e9, off: vec(o.off ?? [0, 0, 0]), curl: o.curl })
      return this
    }
    // ------------------------------------------------ taking, holding, giving, putting down
    /** The thing in the list of things that are held. */
    good(thing) {
      const g = thing instanceof Model ? (thing.asMesh ??= Object.assign(thing.mesh(), { isGrip: thing.isGrip, isPhone: thing.isPhone, grip: thing.grip })) : thing
      const all = this.st.goods
      if (!all.has(g)) all.set(g, new Good(this.st, g))
      return all.get(g)
    }
    /** Where this person stands and looks at a moment, without drawing it. */
    spotAt(t) {
      const { p, r } = this.where(t, this.home?.p ?? this.position, this.home?.r ?? this.rotation.y)
      const m = new T.Matrix4().compose(p, spun(r), this.scale)
      if (this.parent) { this.parent.updateWorldMatrix(true, false); m.premultiply(this.parent.matrixWorld) }
      const q = new T.Quaternion(), s = new T.Vector3(), at = new T.Vector3()
      m.decompose(at, q, s)
      const e = new T.Vector3(0, 0, 1).applyQuaternion(q)
      // Somebody who sits or kneels has the shoulders lower.
      const sit = this.num.sit.get(t), rise = lerp(this.num.hy.get(t), this.num.seat.get(t) + 0.132, sit) - BASE.hy, fore = this.num.hz.get(t) + this.num.slide.get(t) * sit
      return { m, at, r: heading(e), ahead: flatten(e), s: s.y, rise, fore, sits: sit > 0.5, shoulder: side => new T.Vector3((side === 'L' ? 1 : -1) * 0.155, 1.36 + rise, fore).applyMatrix4(m) }
    }
    handsFor(good, o) {
      if (o.hand === 'L' || o.hand === 'R') good.one = true
      const how = (good.how = gripOf(good.g, good.one))
      if (o.hand === 'both' || (o.hand === undefined && how.kind === 'sides')) return ['L', 'R']
      if (o.hand) return [o.hand]
      return null
    }
    /** Is this hand on something else at that time? */
    busy(side, t, but) {
      return [...this.st.goods.values()].some(g => g !== but && g.grabs.some(k => k.who === this && k.s === side && t > k.at - 0.4 && t < k.until + 0.4))
    }
    /**
     * Takes something that stands or lies there. `at` is the moment the hand closes: the arm starts before it. After that
     * the thing is carried (in front of the body, or hanging when it has a handle).
     */
    take(thing, at = 1, o = {}) {
      const good = this.good(thing)
      let hands = this.handsFor(good, o), nearer = null
      if (!hands) {
        nearer = () => {
          const me = this.spotAt(at), x = this.st.placeOf(good, at).sub(me.at).dot(new T.Vector3(me.ahead.z, 0, -me.ahead.x)), s = x > 0.12 ? 'L' : 'R'
          return this.busy(s, at, good) ? (s === 'L' ? 'R' : 'L') : s
        }
        hands = [nearer()]
      }
      const mine = hands.map(s => ({ who: this, s, at, dur: o.dur, until: 1e9, way: 'take', both: hands.length > 1, o, nearer }))
      good.grabs.push(...mine)
      good.steps.push({ at: at + 0.09, dur: o.lift ?? 0.75, kind: 'take', mine, pose: t => this.carry(good, mine.map(k => k.s), t, o) })
      this.watch(good.g, at - 1.1, at + 0.2, o)
      return this
    }
    /** Has it in the hand from the start. */
    hold(thing, side, o = {}) {
      if (typeof side === 'object') (o = side), (side = undefined)
      const good = this.good(thing)
      if (o.grip && good.g.grip === undefined) good.g.grip = o.grip === true ? 'bar' : o.grip
      const hands = this.handsFor(good, { ...o, hand: side ?? o.hand }) ?? ['R']
      const mine = hands.map(s => ({ who: this, s, at: -2, dur: 0.5, until: 1e9, way: 'hold', both: hands.length > 1, o }))
      good.grabs.push(...mine)
      good.steps.push({ at: -1.9, dur: 0.001, kind: 'take', mine, pose: t => this.carry(good, mine.map(k => k.s), t, o) })
      return this
    }
    /** The hands of this person that are on the thing at that time. */
    holding(good, at) { return good.grabs.filter(k => k.who === this && k.at < at && k.until > 1e8 && k.way !== 'also') }
    /** What a hand holds goes over to the other hand, because this one is needed. */
    change(good, k, side, at) {
      const n = { who: this, s: side, at, dur: 0.45, until: k.until, way: 'change', from: [k], o: {}, down: k.down, gave: k.gave }
      k.until = at + 0.08
      k.down = k.gave = undefined
      for (const s of good.steps) if (s.at >= at - 0.05 && s.mine?.includes(k)) s.mine[s.mine.indexOf(k)] = n
      const mine = [n]
      good.steps.push({ at: at - 0.02, dur: 0.5, kind: 'bring', mine, pose: t => this.carry(good, mine.map(q => q.s), t, {}) })
      good.steps.sort((a, b) => a.at - b.at)
      good.grabs.push(n)
      return n
    }
    /** Before a hand goes to somebody it gives what it holds to the other hand. Which hand that is, is only known when everything is planned. */
    freeFor(good, k) {
      if (k.both || k.way === 'also' || k.way === 'meet') return
      const other = k.s === 'L' ? 'R' : 'L', rr = this.reaches.filter(r => r.target?.isPerson && r.s === k.s && r.at > k.at && r.at < k.until - 0.1).sort((a, b) => a.at - b.at)[0]
      if (!rr) return
      if (this.busy(other, rr.at, good) || this.reaches.some(r => r.s === other && r.at < rr.until && r.until > rr.at)) return void this.st.hurried.push(`at ${rr.at.toFixed(1)} s the person in ${this.o.top ?? 'accent'} reaches for somebody with a hand that is full, and the other one is not free. Let them put something down before.`)
      this.change(good, k, other, max(k.at + 0.1, rr.at - 0.1))
      good.steps.sort((a, b) => a.at - b.at)
      good.grabs.sort((a, b) => a.at - b.at)
    }
    /** From when on this person may walk off or turn away: not while hands are still holding each other. */
    freeFrom(t) {
      let from = 0
      for (const g of this.st.goods.values()) for (const k of g.grabs) if (k.who === this && k.until < 1e8 && (k.way === 'meet' ? k.at : k.gave ? k.gave.at : 1e9) < t - 0.02) from = max(from, k.until + 0.2)
      return from
    }
    /** A second hand that only helps lets go before the thing goes on. */
    helped(good, at) { for (const k of good.grabs) if (k.who === this && k.way === 'also' && k.until > at) k.until = at }
    /** Brings what is in the hand somewhere: 'mouth', 'out', 'up', 'chest', 'carry', or a point. */
    bring(thing, to = 'carry', at = 0, dur = 0.7, o = {}) {
      const good = this.good(thing)
      // Which hand it is may still change, when somebody hands it over and the other hand is closer.
      const mine = this.holding(good, at)
      this.noSip(good, at)
      if (mine.length && to === 'mouth') this.sips.push({ good, at, dur, until: 1e9 })
      if (mine.length) good.steps.push({ at, dur, kind: 'bring', mine, pose: t => this.carry(good, mine.map(k => k.s), t, { ...o, to }) })
      return this
    }
    noSip(good, at) { for (const q of this.sips) if (q.good === good && q.until > at) q.until = max(q.at + q.dur, at) }
    /** One sip or more: up to the mouth, a moment there, and down again. */
    sip(cup, at = 1, dur = 1) {
      this.bring(cup, 'mouth', at - 0.6, 0.6).bring(cup, 'carry', at + dur, 0.7)
      return this.pose({ headP: -9 }, at - 0.35, 0.4).pose({ headP: this.pose0.headP }, at + dur, 0.5)
    }
    /** Puts it down on a point (the height of the table) or on a thing (a table, a shelf). `at` is when it stands. */
    put(thing, place, at = 1, o = {}) {
      const good = this.good(thing)
      const mine = this.holding(good, at)
      if (!mine.length) return this
      const dur = o.dur ?? 0.85
      this.helped(good, at - dur)
      this.noSip(good, at - dur)
      let spot = null
      const pose = () => (spot ??= this.setDown(good, place, down.at, mine, o))
      const down = { at, dur, pose, mine, place: Array.isArray(place) || place?.isVector3 ? vec(place) : null }
      good.steps.push((down.step = { at: at - dur, dur, kind: 'put', mine, pose, place: Array.isArray(place) || place?.isVector3 ? vec(place) : null }))
      for (const k of mine) (k.until = at + 0.05), (k.down = down)
      this.watch(good.g, at - dur, at + 0.1, o)
      return this
    }
    /**
     * Gives it to somebody. `at` is the moment both have it. The giver holds it out, the other one takes it with a second
     * grip that leaves room for the first, both hold it for a moment, and only then the giver lets go.
     */
    give(thing, other, at = 1, o = {}) {
      const good = this.good(thing)
      const mine = this.holding(good, at)
      if (!mine.length) return this
      const how = (good.how ??= gripOf(good.g, good.one))
      const two = mine.length > 1
      const share = o.share ?? (two ? 0.55 : 0.36)
      const out = o.dur ?? 0.95
      this.helped(good, at - out)
      this.noSip(good, at - out)
      const deal = { giver: this, taker: other, at, end: at + share, two, out, asked: o.to, step: o.step }
      let spot = null
      const pose = () => (spot ??= this.holdOut(good, mine, deal))
      good.steps.push({ at: at - out, dur: out * 0.86, kind: 'give', mine, pose })
      const hands = (deal.hands = two ? ['L', 'R'] : [o.to ?? 'R'])
      for (const k of mine) (k.until = deal.end), (k.gave = { at: at - out, dur: out, pose, end: deal.end })
      deal.grabs = hands.map(s => ({ who: other, s, at, dur: o.reach, until: 1e9, way: 'get', both: two, deal, from: mine, o: o.taker ?? {} }))
      good.grabs.push(...deal.grabs)
      good.steps.push({ at: deal.end - 0.05, dur: o.lift ?? 0.85, kind: 'got', mine: deal.grabs, pose: t => {
        // The weight arrives: the hand gives way a little and comes back.
        const P = other.carry(good, deal.grabs.map(k => k.s), t, o.taker ?? {}), x = t - deal.end
        const load = o.load ?? (two ? 0.022 : how.kind === 'hang' ? 0.024 : 0.007)
        if (x > 0) P.p.y -= load * 1.9 * exp(-6 * x) * sin(9 * x)
        return P
      } })
      if (o.look !== false) {
        this.look(good.g, at - out - 0.1, 0.3).look(other, at - 0.1, 0.35)
        other.look(good.g, at - 0.9, 0.3).look(this, deal.end + 0.3, 0.4)
      }
      return this
    }
    /** Puts a flower into somebody's hair, behind the ear that is closer to the hand. It stays there. `at` is when it sits. */
    tuck(thing, other, at = 1, o = {}) {
      const good = this.good(thing), mine = this.holding(good, at)
      if (!mine.length) return this
      const dur = o.dur ?? 0.9, how = (good.how ??= gripOf(good.g, good.one)), k = mine[0], giver = this
      this.helped(good, at - dur)
      this.noSip(good, at - dur)
      const top = new T.Vector3(how.at.x, how.box.max.y - 0.016 / how.s, how.at.z).multiplyScalar(how.s)
      let plan = null
      const settle = () => {
        if (plan) return plan
        const me = this.spotAt(at)
        for (const p of [this, other]) p.goHome(), p.solve(at)
        const H = other.headNow(), sh = me.shoulder(k.s), inv = H.q.clone().invert()
        // The ear on the side the hand comes from, so that it never goes across the face.
        const e = Math.sign(sh.clone().sub(H.p).applyQuaternion(inv).x) || 1
        // How far out the hair goes there.
        const hair = [], v = new T.Vector3()
        other.head.updateWorldMatrix(true, true)
        const back = other.head.matrixWorld.clone().invert()
        other.head.traverse(m => {
          const P = m.isMesh && m.geometry.attributes.position
          if (P) for (let i = 0; i < P.count; i++) if (abs(v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld).applyMatrix4(back).y - 0.02) < 0.05 && abs(v.z) < 0.04) hair.push(v.x * e)
        })
        const x = clamp(max(0.09, ...hair), 0.09, 0.16)
        const V = (x, y, z) => new T.Vector3(x, y, z)
        const poseOf = (dir, off) => {
          const d = V(e * dir[0], dir[1], dir[2]).normalize(), dW = d.clone().applyQuaternion(H.q), at_ = V(e * (x + off), 0.045, 0.03).multiplyScalar(H.s).applyQuaternion(H.q).add(H.p)
          const q = new T.Quaternion().setFromUnitVectors(Y, dW).multiply(this.upright(gripNow(k), flatten(at_.clone().sub(sh))))
          return { q: inv.clone().multiply(q), p: at_.sub(top.clone().applyQuaternion(q)).sub(H.p).applyQuaternion(inv) }
        }
        return (plan = { near: poseOf([0.12, 0.92, 0.2], 0.045), in: poseOf([0.42, 0.78, 0.34], 0.012), H })
      }
      const on = (z, H) => ({ p: z.p.clone().applyQuaternion(H.q).add(H.p), q: H.q.clone().multiply(z.q) })
      const down = { at, dur, worn: other, pose: () => { const z = settle(); return on(z.near, z.H) }, get place() {
        // Only roughly, to find out where to stand.
        for (const p of [giver, other]) p.goHome(), p.solve(at)
        const H = other.headNow(), v = flatten(giver.spotAt(at).at.clone().sub(H.p)), side = new T.Vector3(1, 0, 0).applyQuaternion(H.q).multiplyScalar(k.s === 'L' ? -0.1 : 0.1)
        return H.p.clone().addScaledVector(v, 0.02).add(side).add(new T.Vector3(0, -top.y, 0))
      } }
      good.steps.push({ at: at - dur, dur, kind: 'put', mine, pose: () => on(settle().near, other.headNow()), place: null })
      good.steps.push({ at: at + 0.02, dur: 0.2, kind: 'lay', mine: [], pose: () => on(settle().in, other.headNow()) })
      for (const q of mine) (q.until = at + 0.05), (q.down = down)
      good.worn = { by: other, at: at + 0.02 }
      if (o.look !== false) {
        this.look(other, at - dur, 0.3)
        other.look(this, at - dur - 0.1, 0.35)
      }
      return this
    }
    /** Two people meet with one hand each; `at` is the moment they touch. */
    meet(other, at, far, hold, spotOf, shape, o) {
      const good = new Good(this.st, new T.Group())
      this.st.goods.set(good.g, good)
      good.how = { kind: 'hands', s: 1, at: new T.Vector3(), size: new T.Vector3(0.1, 0.1, 0.1), box: new T.Box3(new T.Vector3(-0.05, -0.05, -0.05), new T.Vector3(0.05, 0.05, 0.05)), thin: 0.03 }
      good.when = at
      good.before = () => {
        const A = this.spotAt(at), B = other.spotAt(at), gap = hypot(A.at.x - B.at.x, A.at.z - B.at.z), most = far * (A.s + B.s) / 2
        const mover = A.sits ? (B.sits ? null : other) : this, M = mover === this ? A : B, F = mover === this ? B : A, rest = mover === this ? other : this
        const face = (who, z, to) => { const r = heading(flatten(to.clone().sub(z.at))); if (!z.sits && abs(atan2(sin(r - z.r), cos(r - z.r))) > 0.3) who.face_(r, at - 0.62, who.freeFrom(at)) }
        let best = null
        if (gap > most + 0.12 && o.step !== false && mover) {
          const base = atan2(M.at.x - F.at.x, M.at.z - F.at.z)
          for (const a of [0, 0.3, -0.3, 0.6, -0.6, 1, -1, 1.5, -1.5, 2.2, -2.2, PI]) {
            const q = F.at.clone().add(new T.Vector3(sin(base + a), 0, cos(base + a)).multiplyScalar(most)).setY(M.at.y), to = flatten(F.at.clone().sub(q))
            if ((F.sits && -to.dot(F.ahead) < 0.35) || !mover.free(q, q.y, to)) continue
            const way = mover.route(M.at, q, q.y, at)
            if (!way) continue
            const long = way.reduce((l, v, k) => l + hypot(v.x - (k ? way[k - 1] : M.at).x, v.z - (k ? way[k - 1] : M.at).z), 0), cost = long + abs(a) * 0.4
            if (!best || cost < best.cost) best = { cost, q, long, to }
          }
          if (!best) this.st.hurried.push(`at ${at.toFixed(1)} s two people should touch hands, but there is no way for them to get to each other. Put them on the same side of what stands between them.`)
        }
        if (best) {
          const end = at - 0.6, from = max(0, mover.freeFrom(at), end - clamp(0.45 + best.long * 0.75, 0.5, 2.4))
          if (best.long / max(0.1, end - from) > 2.4) this.st.hurried.push(`at ${at.toFixed(1)} s two people touch hands, but the way there (${best.long.toFixed(1)} m) is too long for the time. Do it later or let them start closer.`)
          mover.lead(best.q, heading(best.to), from, max(from + 0.35, end), at + hold + 0.1)
          face(rest, F, best.q)
        } else { face(this, A, B.at); face(other, B, A.at) }
        // Hands that only touch: everybody takes the one that is closer.
        if (o.any) {
          const c = mid(), M = c.p.clone().add(spotOf(at, c))
          for (const k of good.grabs) {
            const z = k.who.spotAt(at), cost = g => strain(z, g, M) + (k.who.busy(g, at, good) ? 3 : 0) + (g === 'L' ? 0.25 : 0)
            k.s = cost('L') < cost('R') ? 'L' : 'R'
          }
        }
      }
      let m = null
      const mid = () => {
        if (m) return m
        const A = this.spotAt(at), B = other.spotAt(at), to = flatten(B.at.clone().sub(A.at))
        return (m = { p: A.at.clone().lerp(B.at, 0.5), q: spun(heading(to)), s: (A.s + B.s) / 2, sh: [A, B].map(z => ({ y: (1.36 + z.rise) * z.s, s: z.s })).sort((a, b) => a.y - b.y) })
      }
      good.steps.push({ at: -9, dur: 0.001, kind: 'meet', pose: t => { const c = mid(); return { p: c.p.clone().add(spotOf(t, c)), q: c.q.clone() } } })
      for (const who of [this, other]) good.grabs.push({ who, s: 'R', at, dur: o.dur ?? 0.62, until: at + hold, way: 'meet', make: () => shape(who === this ? 1 : -1, who.spotAt(at).s), o: {} })
      if (o.look !== false) for (const [a, b] of [[this, other], [other, this]]) if (!a.looks.some(l => l.at > at - 1.2 && l.at < at + hold)) a.look(b, at - 0.7, 0.35)
      return this
    }
    /** Shakes hands with somebody, up and down two or three times. */
    shake(other, at = 1, dur = 1.3, o = {}) {
      // The hands cross a little, web against web, and the fingers close around the other one's edge.
      const back = 0.128, tilt = 0.3, frame = d => { const y = new T.Vector3(0, -sin(tilt), d * cos(tilt)), z = new T.Vector3(d, 0, 0); return { y, z, X: y.clone().cross(z), o: y.clone().multiplyScalar(-back / 2).addScaledVector(z, -0.0168) } }
      const A = frame(1), B = frame(-1), there = [], q = handGeo(curled(0.16, 0.05), '#000', 2).attributes.position
      for (let k = 0; k < q.count; k++) {
        const v = B.o.clone().addScaledVector(B.X, q.getX(k)).addScaledVector(B.y, q.getY(k)).addScaledVector(B.z, q.getZ(k)).sub(A.o)
        there.push(v.dot(A.X), v.dot(A.y), v.dot(A.z))
      }
      const f = closeOn(new Float32Array(there), 'wrap').closed
      const beat = t => { const x = t - at - 0.12; return x < 0 || x > dur - 0.2 ? 0 : 0.028 * sin(x * PI * 2 * (o.speed ?? 2.4)) * smooth(0, 0.12, x) * smooth(dur - 0.2, dur - 0.5, x) }
      return this.meet(other, at, 0.92, dur, (t, c) => new T.Vector3(0, lerp(c.sh[0].y - 0.27 * c.sh[0].s, c.sh[1].y - 0.33 * c.sh[1].s, 0.5) + beat(t) * c.s, 0), (d, sP) => {
        const { y, z, X, o } = frame(d)
        return { q: quat(y.clone().cross(z), y, z), o: o.multiplyScalar(sP), X, y, z, closed: f, open: opened(f, 'wrap'), kind: 'wrap', at: new T.Vector3(), hook: new T.Vector3(0, back / 2, 0.0168) }
      }, o)
    }
    /** A high five: the hands meet at `at`. */
    highfive(other, at = 1, o = {}) {
      const f = curled(0, 0.2)
      return this.meet(other, at, 0.86, 0.1, (t, c) => new T.Vector3(0, c.sh[0].y + 0.23 * c.sh[0].s, 0), (d, sP) => {
        const z = new T.Vector3(0, 0, d), y = new T.Vector3(0, 1, 0).addScaledVector(z, 0.12).normalize()
        z.addScaledVector(y, -z.dot(y)).normalize()
        return { q: quat(y.clone().cross(z), y, z), o: y.clone().multiplyScalar(-0.075 * sP).addScaledVector(z, -0.0165 * sP), X: y.clone().cross(z), y, z, closed: f, open: curled(0.06, 0.16), kind: 'slap', at: new T.Vector3(), hook: new T.Vector3(0, 0.075, 0.0165) }
      }, { dur: 0.56, any: true, ...o })
    }
    /** The eyes go to the thing before the hand does, and leave it when it is in the hand. */
    watch(target, a, b, o) {
      if (o.look === false || this.looks.some(l => l.at > a - 0.4 && l.at < b)) return
      this.look(target, a, 0.28)
      this.looks.push({ at: b, dur: 0.45, target: null })
    }

    /**
     * Two people take each other in their arms. `at` is the moment they touch. They step together and lean in until the chests
     * meet, the heads go past each other, and the hands lie on the other one's back. For a child the grown-up goes down on both
     * knees. Afterwards they step apart again ({ apart: false }: they stay close).
     */
    hug(other, at = 1, dur = 1.6, o = {}) {
      const A = this.spotAt(at), B = other.spotAt(at), end = at + dur
      const d = flatten(B.at.clone().sub(A.at)), gap = hypot(A.at.x - B.at.x, A.at.z - B.at.z), size = (A.s + B.s) / 2
      const tall = A.s >= B.s ? this : other, more = 1.355 * abs(A.s - B.s) / max(A.s, B.s), how = more > 0.32 ? 'knees' : more > 0.06 ? 'tall' : 'level'
      const deep = p => (0.119 * p.fit * (p.o.build ?? 1) + 0.009) * p.scale.y
      // Room for the feet: the upper bodies lean over it.
      const room = how === 'knees' ? 0.015 : lerp(0.1, 0.005, smooth(0.1, 0.22, more)) * size, apart = deep(this) + deep(other) + room
      const left = new T.Vector3(d.z, 0, -d.x), stay = how === 'knees' ? (tall === this ? A : B).at : null
      for (const [who, me, s] of [[this, A, 1], [other, B, -1]]) {
        const down = how === 'knees' && who === tall, low = how === 'tall' && who === tall ? clamp(more - 0.1, 0, 0.035) : 0
        const mid = stay ? stay.clone().addScaledVector(d, (tall === this ? 0.5 : -0.5) * apart) : A.at.clone().lerp(B.at, 0.5)
        const near = mid.clone().addScaledVector(d, -s * apart / 2).addScaledVector(left, -s * 0.055 * size).setY(me.at.y)
        const far = hypot(near.x - me.at.x, near.z - me.at.z), r = heading(d.clone().multiplyScalar(s)), sec = clamp(0.45 + 0.8 * far, 0.5, 1.6)
        const stop = at - (down ? 0.95 : 0.12), off = abs(atan2(sin(r - me.r), cos(r - me.r)))
        if (off > 0.05) who.turn(r / DEG, stop - sec - (off > 0.6 ? 0.3 : 0), 0.45)
        if (far > 0.01) who.walk([near.x, near.z], stop - sec, sec, { turn: r / DEG })
        if (o.apart !== false && !down) {
          const wide = clamp(gap, 0.85, 1) * size, back = mid.clone().addScaledVector(d, -s * (stay ? wide - apart / 2 : wide / 2))
          who.walk([back.x, back.z], end + 0.2, 0.75, { turn: r / DEG, back: true })
        }
        // How far each one leans so that the chests meet over the feet. Whose head comes to the chest of the other one stays straight.
        const small = how === 'tall' && who !== tall, part = how === 'tall' ? lerp(0.5, small ? 0.12 : 0.88, smooth(0.06, 0.2, more)) : 0.5
        let lean = 0
        while (lean < 30 && who.leansTo(lean, small ? 0 : 6) < ((room + 0.032) * part) / me.s) lean += 0.5
        ;(who.hugs ??= []).push({ other: who === this ? other : this, at, end, how, down, small, lean, low, from: at - (down ? 0.95 : 0.6) })
        if (o.look !== false) {
          who.look(who === this ? other : this, at - 1.2, 0.35)
          who.looks.push({ at: at - 0.45, dur: 0.4, target: null })
          who.look(who === this ? other : this, end + 0.25, 0.4)
        }
      }
      return this
    }
    /** How far forward the chest comes when the back leans so much. */
    leansTo(lean, hunch) {
      let x = 0
      for (let k = 0; k < 9; k++) x += 0.047 * sin((lean * smooth(0, 0.7, k / 12) + hunch * smooth(0.35, 1, k / 12)) * DEG)
      return x
    }
    /** The body during a hug: leaning in, the head past the other one's, the arms open first. Changes the numbers of this moment. */
    inArms(S, t) {
      for (const h of this.hugs ?? []) {
        const x = span(h.from, h.at - (h.down ? 0.3 : 0.05), t) * (1 - span(h.end + (h.down ? 0.5 : 0.1), h.end + (h.down ? 1.2 : 0.7), t)), open = span(h.at - 0.95, h.at - 0.4, t) * (1 - span(h.end + 0.55, h.end + 1.15, t))
        const to = (list, x) => { for (const k in list) S[k] = lerp(S[k], list[k], x) }
        if (open > 0) {
          to(both({ aBx: 0.25, aBy: -0.24, aBz: 0.32, eB: 70, cB: 0.08, pB: 0, rB: 0, tB: 0 }), open)
          if (!h.small) to({ aRx: 0.24, aRy: 0, aRz: 0.34 }, open)
          if (h.how === 'tall') to(h.small ? both({ aBx: 0.27, aBy: -0.3, aBz: 0.3 }) : { aLx: 0.3, aLy: -0.16, aLz: 0.3, aRx: 0.28, aRy: -0.1 }, open)
          to({ crossing: 0, thinking: 0, hiding: 0, palming: 0, akimbo: 0, waving: 0 }, open)
          if (!this.faced) S.smile = max(S.smile, 0.6 * open)
        }
        if (x <= 0) continue
        to({ lean: h.lean, hunch: h.small ? 0 : 6, tilt: 0, twist: 0, hipTurn: 0, side: -6, headR: 3, headY: h.small ? -58 : -6, headP: h.how === 'knees' && !h.down ? -14 : -4, sit: 0 }, x)
        if (h.down) to({ hy: 0.5, hz: 0, fLx: 0.1, fRx: 0.1, fLy: 0.1, fRy: 0.1, fLz: -0.4, fRz: -0.4, gL: 64, gR: 64, oL: 2, oR: 2, knee: 4 }, x)
        else to({ hy: BASE.hy - h.low, hz: 0 }, x)
      }
    }
    /** Where the hands lie on the back of the other one, in the measure of the own body. */
    onBack(free, t, put) {
      for (const h of this.hugs ?? []) {
        if (!h.other.trunk) continue
        const { M, s } = this.toMe(h.other), little = max(0, 1 / s - 1)
        for (const [k, side] of [['L', 1], ['R', -1]]) {
          // The right arm goes over the shoulder, the left one under the arm: the heads are where the left ones would come over.
          // Who is much smaller has both arms under.
          const over = side < 0 && !h.small, high = h.how === 'tall' && !h.small ? 0.15 : -0.1 * little
          // The arm below comes out first.
          const x = span(h.at - 0.25, h.at + 0.3, t) * (1 - (over ? span(h.end + 0.02, h.end + 0.52, t) : span(h.end - 0.18, h.end + 0.3, t)))
          if (x <= 0) continue
          // As far around the back as the arm goes.
          const at = u => {
            const c = h.other.trunk.on(over ? lerp((h.how === 'tall' ? 0.74 : 0.68) + 0.2 * little, 0.88, u) : lerp(0.45, 0.4, u) + high, -side * (over ? lerp(158, 125, u) : lerp(high > 0 ? 140 : 158, 100, u)), 0.0165 / s * this.scale.y)
            const along = new T.Vector3(0, over ? min(-0.25, 1.6 * little - 1) : 0.1, 0).applyQuaternion(c.q).add(new T.Vector3(c.n.z, 0, -c.n.x).multiplyScalar(-side * (over ? 0.55 + little : 1)))
            const palm = c.n.clone().negate().transformDirection(M), y = along.addScaledVector(c.n, -along.dot(c.n)).transformDirection(M)
            c.p.applyMatrix4(M)
            // It goes on a little where the arm comes from, so that the wrist does not break.
            const from = c.p.clone().sub(free[k].S0).normalize()
            y.addScaledVector(from.addScaledVector(palm, -from.dot(palm)), 0.8).normalize()
            return { W: c.p.addScaledVector(y, -0.078), y, palm }
          }
          let u = 0, q = at(0)
          const long = over ? 0.505 : 0.4
          if (q.W.distanceTo(free[k].S0) > long) {
            let a = 0, b = 1
            for (let n = 0; n < 9; n++) { u = (a + b) / 2; q = at(u); q.W.distanceTo(free[k].S0) > long ? (a = u) : (b = u) }
          }
          // The arms go around the outside, on the way there and on the way back.
          q.W.addScaledVector(X, side * 0.26 * (1 - x))
          put(k, x, q.W, q.y, q.palm, over ? new T.Vector3(side * 0.6, max(-0.2, 1 - 2.4 * little), 0) : new T.Vector3(side, h.how !== 'tall' ? -0.6 : h.small ? -1.5 : 0.2, 0), [3, 6, 9, 7, 1, 5, 9, 7, -1.5, 5, 9, 7, -5, 7, 10, 8, 34, 8, 20, 8, 6, 6], false)
        }
      }
    }
    /** Whom a reach goes to, and how: 'around' somebody beside, on the 'back' of somebody much taller, 'on' the shoulder of somebody in front, or only 'near' them. */
    towards(rr) {
      if (rr.whom !== undefined) return rr.whom
      rr.whom = null
      const t = rr.at + rr.dur, me = this.spotAt(t), all = rr.target.isPerson ? [rr.target] : rr.target.isObject3D ? [] : this.st.people
      for (const q of all) {
        if (q === this) continue
        const b = q.spotAt(t), left = new T.Vector3(b.ahead.z, 0, -b.ahead.x), bare = q === rr.target && rr.off.lengthSq() < 1e-6
        const seen = v => { const d = v.clone().sub(b.at).multiplyScalar(1 / b.s); return [d.dot(left), d.y - b.rise, d.dot(b.ahead) - b.fore] }
        const goal = q === rr.target ? rr.off.clone().applyMatrix4(b.m) : vec(rr.target).add(rr.off), [x, y, z] = seen(goal), mine = seen(me.at), hand = seen(me.shoulder(rr.s))
        if (!bare && (abs(x) > 0.32 || abs(z) > 0.3 || y < 0.75 || y > 1.65)) continue
        // Around somebody only when both look the same way, shoulder to shoulder. Otherwise the hand goes on the shoulder that is closer.
        const tall = b.shoulder('L').y - me.shoulder('L').y > 0.13 * me.s, same = me.ahead.dot(b.ahead), far = mine[0] > 0 ? -1 : 1
        const beside = abs(mine[0]) > abs(mine[2]) && (tall ? same > 0.3 : same > 0.85 && abs(mine[2]) < 0.35)
        if (beside && (bare || (x * far > 0 && y > 1.12))) return (rr.whom = { q, how: tall ? 'back' : 'around', side: far })
        if (bare || (abs(y - 1.36) < 0.15 && abs(x) > 0.05)) return (rr.whom = { q, how: 'on', side: Math.sign(bare ? hand[0] : x) || 1 })
        return (rr.whom = { q, how: 'near' })
      }
      return null
    }
    /** How far a hand is on its way at a moment, 0 to 1. Around somebody it is a long way. */
    onWay(rr, t) {
      const d = this.towards(rr)?.how === 'around' ? max(0.9, rr.dur) : rr.dur
      return smooth(rr.at, rr.at + d, t) * (1 - smooth(rr.until, rr.until + d, t))
    }
    /**
     * A hand that goes to somebody's shoulder: first up, then over the shoulder, then down on it. It lies on top, the fingers over
     * the edge. Around somebody beside the arm goes behind the neck, and as far as it is long. Who is much smaller puts the arm
     * around the back.
     */
    overShoulder(rr, x, W0, S0, s, yaw) {
      const w = this.towards(rr)
      if (!w || w.how === 'near' || !w.q.trunk || !w.q.joints) return null
      const { q, side } = w, { M, s: size } = this.toMe(q), k = side > 0 ? 'L' : 'R', V = (x, y, z) => new T.Vector3(x, y, z), round = w.how === 'around', back = w.how === 'back'
      const chest = q.trunk.at(0.84), turned = v => v.applyQuaternion(chest.q), me = S0.clone().applyMatrix4(M.clone().invert())
      const low = back ? clamp(q.trunk.out(me).f - 0.1, 0.1, 0.72) : 0
      const cap = u => {
        if (back) {
          const c = q.trunk.on(low, side * lerp(150, 235, u), 0.0165 / size), y = new T.Vector3(c.n.z, 0, -c.n.x).multiplyScalar(-side).transformDirection(M)
          return { W: c.p.applyMatrix4(M).addScaledVector(y, -0.078), y, palm: c.n.negate().transformDirection(M) }
        }
        const n = turned(round ? V(side * lerp(0.35, 0, u), 0.85, lerp(-0.3, -1, u)) : V(side * 0.15, 1, 0.12)).normalize()
        const p = q.joints[k].clone().lerp(chest.p.clone().add(turned(V(side * lerp(0.1, -0.1, smooth(0.4, 1, u)), 0.01, -0.06))), smooth(0, 0.6, u)).addScaledVector(n, q.girth(0) - 0.004 + 0.0165 / size)
        const y = round ? turned(V(side, -0.5, 0.25)) : p.clone().sub(me).normalize()
        const palm = n.clone().negate().transformDirection(M)
        y.addScaledVector(n, -y.dot(n)).transformDirection(M)
        return { W: p.applyMatrix4(M).addScaledVector(y, -0.078), y, palm }
      }
      const long = back ? 0.42 : 0.5
      let c = cap(0)
      if ((round || back) && c.W.distanceTo(S0) > long) {
        let a = 0, b = 1
        for (let n = 0; n < 8; n++) { const u = (a + b) / 2; c = cap(u); c.W.distanceTo(S0) > long ? (a = u) : (b = u) }
      }
      // The shoulder goes along a little when the arm is too short.
      const miss = c.W.distanceTo(S0) - 0.525
      if (miss > 0) S0.addScaledVector(c.W.clone().sub(S0).normalize(), min(0.07, miss) * x)
      const turn = v => v.applyQuaternion(yaw)
      if (round) {
        // The way around: up between the two, just over the near shoulder, no higher than the chin, and down behind the neck.
        const over = q.joints[side > 0 ? 'R' : 'L'].clone().add(turned(V(-side * 0.01, 0.165, 0.0))).applyMatrix4(M), neck = chest.p.clone().add(turned(V(-side * 0.1, 0.1, -0.17))).applyMatrix4(M)
        const front = turn(V(s * 0.1, 0, 0.27)).add(S0).setY(min(S0.y - 0.12, over.y - 0.1))
        const spots = [front, over, neck].map(v => v.sub(S0).clampLength(0.12, 0.52).add(S0))
        W0.copy(new T.CatmullRomCurve3([W0.clone(), ...spots, c.W], false, 'centripetal').getPointAt(clamp(x)))
      } else {
        // Up behind, or to a spot just above the shoulder and down on it, the elbow bent on the way. As directions from the own shoulder.
        const from = W0.clone().sub(S0), to = c.W.clone().sub(S0), far = lerp(from.length(), to.length(), x) * (back ? 1 : 1 - 0.18 * sin(PI * x))
        const list = [from.normalize(), ...(back ? [turn(V(0, -0.9, -0.5)), turn(V(s * 0.3, -0.3, -1))] : [turn(V(0, 0.2, 0.1)).add(to)]).map(v => v.normalize()), to.normalize()]
        for (let n = list.length - 1; n > 0; n--) for (let i = 0; i < n; i++) list[i].lerp(list[i + 1], x)
        W0.copy(S0).addScaledVector(list[0].normalize(), far)
      }
      const on = smooth(0.7, 1, x)
      const pole = turn(round ? V(0, -1, -0.3).lerp(V(0, 0.5, -1), smooth(0.35, 0.75, x)) : back ? V(0, -0.7, -1) : V(s * 0.6, -1, -0.1))
      return { x: smooth(0, 0.25, x), near: on, clear: on, turn: smooth(0.4, 0.95, x), W: c.W, y: c.y, palm: c.palm, pole, fingers: [4, 12, 18, 14, 1.5, 11, 18, 14, -2, 12, 19, 14, -6, 14, 20, 15, 36, 16, 20, 14, 6, 10] }
    }
    /** Once everything is planned: the back helps a hand that reaches for a handle, and the hand lets go when the handle gets too far away. */
    toHandles() {
      for (const rr of this.reaches) {
        const g = rr.target
        if (!g?.isObject3D || g.isPerson || rr.off.lengthSq() > 1e-6) continue
        if (!g.touch) { rr.box = boxOf(g); continue }
        const t = rr.at + rr.dur, me = this.spotAt(t), sh = me.shoulder(rr.s), open = this.st.tracks.get(g)?.open
        rr.side = g.worldToLocal(sh.clone()).z < 0 ? -1 : 1
        const at = q => g.touch(open ? open.get(q) : g.open, rr.side).p, p = at(t), end = min(rr.until, t + 20), long = 0.66 * me.s
        if (p.distanceTo(sh) > 1.05 * me.s) { this.st.hurried.push(`at ${t.toFixed(1)} s a hand reaches for a handle that is ${(p.distanceTo(sh) - long).toFixed(1)} m too far away. Let them stand closer.`); continue }
        // Where it goes along, they lean a little further from the start.
        const to = p.clone()
        for (let q = t; q < end && to.distanceTo(p) < 0.08 * me.s; q += 0.03) to.copy(at(q))
        const b = { a: rr.at, b: t, c: rr.until, d: 0.6, lean: 0, legs: null, both: true, front: null, idle: null, twist: rr.s === 'L' ? -10 : 10 }
        this.bends.push(b)
        for (; b.lean < 30; b.lean += 2) {
          this.goHome()
          this.solve(t)
          if (to.distanceTo(this.frame.sh[rr.s]) < long) break
        }
        const lean = this.frame.sh[rr.s].clone().sub(sh)
        for (let q = t; q < end; q += 0.03) if (at(q).distanceTo(this.spotAt(q).shoulder(rr.s).add(lean)) > long) { rr.until = max(t + 0.1, q); break }
        b.c = rr.until
      }
    }
    /** Where a hand goes that reaches for something: a point, a handle, or the nearest spot of a thing a little below the shoulder. Never where it stands on the floor. */
    goalOf(rr, sh) {
      const g = rr.target
      if (!g.isObject3D) return vec(g).add(rr.off)
      if (rr.side) return g.touch(g.open, rr.side).p
      if (!rr.box || rr.box.isEmpty()) return g.localToWorld(rr.off.clone())
      const v = g.worldToLocal(sh.clone().setY(sh.y - 0.22 * this.scale.y))
      return g.localToWorld(rr.box.clampPoint(v, v))
    }
    /** A hand on a handle: from above, the palm on top, the fingers around it. It goes along with it. */
    onHandle(rr, x, W0, S0, s, yaw) {
      if (!rr.side) return null
      const size = this.scale.y, inv = this.body.matrixWorld.clone().invert(), h = rr.target.touch(rr.target.open, rr.side), f = fistOn(h.r / size)
      const p = h.p.applyMatrix4(inv), l = h.l.transformDirection(inv), n = h.n.transformDirection(inv), pole = new T.Vector3(s * 0.5, -1, -0.35).applyQuaternion(yaw)
      const W = p.clone().addScaledVector(S0.clone().sub(p).normalize(), 0.075), y = new T.Vector3(), palm = new T.Vector3()
      const miss = W.distanceTo(S0) - 0.525
      if (miss > 0) S0.addScaledVector(W.clone().sub(S0).normalize(), min(0.07, miss) * x)
      for (let k = 0; k < 3; k++) {
        y.copy(W).sub(bend(S0, W.clone(), UPPER, LOWER, pole)).normalize()
        y.addScaledVector(l, -0.75 * y.dot(l)).normalize()
        palm.copy(l).cross(y).normalize()
        if (palm.y > 0) palm.negate()
        W.copy(p).addScaledVector(y, -f.hook.y).addScaledVector(palm, -f.hook.z)
      }
      // It comes from above and a little from the front, half open.
      const off = 1 - smooth(0.7, 1, x), to = W.clone().addScaledVector(palm, -0.05 * off).addScaledVector(n, 0.05 * off)
      W0.copy(arc(S0, W0, to, x, s))
      return { x, near: 0, turn: smooth(0.3, 0.9, x), W, y, palm, pole, fingers: mixed(mixed(curled(0.2, 0.05), f.closed, 0.35), f.closed, smooth(0.8, 1, x)) }
    }
    /** From the measure of somebody else's body to the own one. */
    toMe(other) {
      const M = this.body.matrixWorld.clone().invert().multiply(other.body.matrixWorld)
      return { M, s: other.scale.y / this.scale.y }
    }
    /** The bodies an arm keeps out of now: the own one, and the one it is around. */
    around(t) {
      const list = [{ out: this.trunk.out, head: this.head }]
      for (const h of this.hugs ?? []) if (t > h.at - 0.7 && t < h.end + 0.7 && h.other.trunk) list.push(this.bodyOf(h.other))
      for (const rr of this.reaches) if (t > rr.at && t < rr.until + max(0.9, rr.dur)) { const w = this.towards(rr); if (w?.q.trunk) list.push(this.bodyOf(w.q)) }
      return list
    }
    bodyOf(other) {
      const { M, s } = this.toMe(other), back = M.clone().invert(), p = new T.Vector3(), H = other.skull
      const head = { position: H.position.clone().applyMatrix4(M), quaternion: new T.Quaternion().setFromRotationMatrix(M).multiply(H.quaternion), scale: { x: H.scale.x * s } }
      return { other: true, head, out: v => { const o = other.trunk.out(p.copy(v).applyMatrix4(back)); return { d: o.d * s, n: o.n.transformDirection(M), f: o.f } } }
    }

    // ------------------------------------------------ arms and the own body
    /** How thick the arm is with its sleeve, from the shoulder (0) to the wrist (1). */
    girth(x) { return this.short ? lerp(0.053, 0.027, smooth(0.05, 1.05, x)) * (x < this.sleeve ? 1.27 : 1) + 0.003 : (this.fit === 1 ? 1.06 : 1.2) * lerp(0.058, 0.038, x) }
    /** Between two poses the hand goes around the shoulder. The numbers alone would take it straight through chin and chest. */
    swung(k, t, a) {
      const track = ['x', 'y', 'z'].map(c => this.num[`a${k}${c}`])
      if (!track.some(q => q.keys.some(m => t > m.at && t < m.at + m.dur))) return a
      const steps = [], v = new T.Vector3(...track.map(q => q.v0)), o = new T.Vector3()
      track.forEach((q, i) => q.keys.forEach(m => {
        if (m.at > t) return
        const z = steps.find(z => z.m.at === m.at && z.m.dur === m.dur) ?? steps[steps.push({ m, to: [] }) - 1]
        z.to[i] = m.v
      }))
      for (const { m, to } of steps.sort((p, q) => p.m.at - q.m.at)) v.copy(arc(o, v, new T.Vector3(to[0] ?? v.x, to[1] ?? v.y, to[2] ?? v.z), m.dur < 0.01 || t >= m.at + m.dur ? 1 : m.e((t - m.at) / m.dur), 1))
      a.x += v.x - track[0].get(t)
      a.y += v.y - track[1].get(t)
      a.z += v.z - track[2].get(t)
      return a
    }
    /** Moves a wrist until the wrist and the hand are outside of every body in the list and outside of the own head. */
    keepOut(W0, y, bodies, lies, long = 1) {
      const p = new T.Vector3(), heads = bodies.map(b => b.head).map(H => [H, H.quaternion.clone().invert()])
      for (const [u, r] of [[0, this.girth(1)], [0.08 * long, 0.022], [0.15 * long, 0.014]]) {
        for (const b of bodies) {
          const o = b.out(p.copy(W0).addScaledVector(y, u)), m = lerp(r, min(r, 0.014), lies) - o.d
          if (m > 0) W0.addScaledVector(o.n, m)
        }
        for (const [H, back] of heads) {
          const v = p.copy(W0).addScaledVector(y, u).sub(H.position), q = v.clone().applyQuaternion(back), more = lerp(r + 0.02, 0.002, smooth(0.6, 1, lies)), k = H.scale.x
          const l = hypot(q.x / (0.084 * k + more), q.y / (0.115 * k + more), q.z / (0.096 * k + more))
          if (l < 1) W0.addScaledVector(v, (1 - l) / max(l, 0.3))
        }
      }
    }
    /**
     * Where the hands lie in poses that touch the own body: on the other arm, under an elbow, over the eyes, on the hips.
     * For each hand a list of { how much, wrist, where it points, where the palm looks, which way the elbow goes, fingers }.
     */
    lying(S, free, trunk, yaw, t) {
      const all = { L: [], R: [] }, V = (x, y, z) => new T.Vector3(x, y, z), H = this.head, size = H.scale.x
      const put = (k, x, W, y, palm, pole, fingers, lead = true, fist = false) => {
        x *= 1 - S[`own${k}`]
        if (x <= 0) return
        y.normalize()
        palm.addScaledVector(y, -palm.dot(y)).normalize()
        all[k].push({ x, turn: lead ? 1 - (1 - x) ** 2 : x, W, y, palm, pole, fingers, fist })
        S[`r${k}`] *= 1 - x
      }
      const FLAT = [2, 10, 12, 9, 0.5, 9, 13, 9, -1, 9, 14, 9, -3, 11, 15, 10, 34, 8, 18, 8, 4, 6]
      this.onBack(free, t, put)
      if (S.crossing > 0) {
        // One forearm lies on the chest, the other one on top of it.
        const c = trunk.at(0.4), back = c.q.clone().invert(), [, deep, fore] = trunk.row(0.42), r = this.girth(0.78) * 0.94, A = {}
        let low = 0
        for (const [k, s, over] of [['L', 1, 0], ['R', -1, 1]]) {
          const S0 = free[k].S0.clone().sub(c.p).applyQuaternion(back)
          const E = (over ? V(s * 0.08, -0.72, 0.8) : V(s * 0.2, -0.78, 0.52)).normalize().multiplyScalar(UPPER).add(S0)
          const cross = V(0, over ? low + 0.088 : (low = E.y - 0.022), deep + fore + r + (over ? sqrt(max(0, (2 * r) ** 2 - 0.088 ** 2)) : 0))
          const W = cross.sub(E).normalize().multiplyScalar(LOWER).add(E)
          A[k] = [S0, E, W].map(v => v.applyQuaternion(c.q).add(c.p))
        }
        // The upper hand lies on the other upper arm.
        const [S1, E1] = A.L, up = E1.clone().sub(S1).normalize(), n = V(-0.25, 0, 1).applyQuaternion(c.q)
        const spot = S1.clone().lerp(E1, 0.74), W = A.R[2], T1 = spot.clone().addScaledVector(n.addScaledVector(up, -n.dot(up)).normalize(), this.girth(0.4) + 0.0165), y = T1.sub(W)
        put('R', S.crossing, W, y, spot.sub(W.clone().addScaledVector(y.clone().normalize(), 0.09)), A.R[1].clone().sub(A.R[0]), [7, 16, 20, 14, 2, 15, 20, 14, -3, 15, 21, 14, -8, 17, 22, 15, 38, 12, 22, 10, 6, 8])
        // The lower one is tucked in between the ribs and the other arm.
        const in_ = trunk.on(0.4, -78, 0.018)
        put('L', S.crossing, A.L[2], in_.p.sub(A.L[2]), in_.n.negate(), A.L[1].clone().sub(A.L[0]), FLAT)
      }
      if (S.thinking > 0) {
        // The chin rests on the closed hand, and the elbow of that arm in the other hand.
        const S0 = free.R.S0, chin = V(0, -0.096, 0.052).multiplyScalar(size).applyQuaternion(H.quaternion).add(H.position)
        const y = V(0.12, 0.94, -0.3).applyQuaternion(yaw).normalize(), palm = V(0.35, 0.2, -0.9).applyQuaternion(yaw)
        palm.addScaledVector(y, -palm.dot(y)).normalize()
        const W = chin.addScaledVector(y, -0.1).addScaledVector(palm, -0.03), r = this.girth(0.7)
        const pole = clearOf(S0, W, V(-0.3, -0.85, 0.5).applyQuaternion(yaw), r, [{ out: trunk.out, head: H }])
        const E = bend(S0, W.clone(), UPPER, LOWER, pole)
        E.addScaledVector(W.clone().sub(E).normalize().sub(E.clone().sub(S0).normalize()), 0.021) // the joint is drawn round
        put('R', S.thinking, W, y, palm, pole, [6, 50, 60, 30, 2, 68, 82, 44, -2, 72, 84, 46, -7, 74, 84, 46, 26, 30, 6, 40, -10, 30], true, true)
        const y2 = V(-1, 0.08, 0.12).applyQuaternion(yaw).normalize()
        put('L', S.thinking, E.addScaledVector(Y, -this.girth(0.56) - 0.0165).addScaledVector(y2, -0.078), y2, V(0, 1, 0), V(0.8, -0.5, 0.3).applyQuaternion(yaw), [6, 12, 20, 14, 2, 11, 20, 14, -2, 12, 21, 14, -7, 14, 22, 15, 40, 30, 24, 28, 10, 20])
      }
      // A hand flat against the face: which way the back of it looks, where a spot of the face lies under it, and which way it points.
      const face = (n, spot, up, along, off) => {
        n.normalize()
        const h = hypot(0.0835 * n.x, 0.112 * n.y, 0.0945 * n.z)
        const y = up.addScaledVector(n, -up.dot(n)).normalize().applyQuaternion(H.quaternion)
        const W = spot.addScaledVector(n, h - spot.dot(n)).multiplyScalar(size).applyQuaternion(H.quaternion).add(H.position)
        n.applyQuaternion(H.quaternion)
        return { W: W.addScaledVector(n, 0.0165 + off).addScaledVector(y, -along), y, palm: n.clone().negate() }
      }
      // Under the edge of a cap or a woollen hat, not through it.
      const hat = this.o.cap || /cap|beanie/.test(this.o.hair)
      if (S.hiding > 0) for (const [k, s] of [['L', 1], ['R', -1]]) {
        const q = face(V(s * 0.46, -0.03, 0.89), V(s * (hat ? 0.033 : 0.04), 0.012, 0.09), V(-s * 0.24, 1, 0), hat ? 0.13 : 0.1, hat ? 0.004 : -0.002)
        put(k, S.hiding, q.W, q.y, q.palm, V(s * 0.5, -1, 0.15).applyQuaternion(yaw), hat ? [1, 3, 5, 4, 0, 3, 5, 4, -0.5, 3, 5, 4, -1.5, 4, 6, 4, 34, 6, 20, 6, 8, 6] : [1, 7, 12, 10, 0, 7, 13, 10, -0.5, 7, 13, 10, -1.5, 8, 14, 10, 34, 6, 20, 6, 8, 6])
      }
      if (S.palming > 0) {
        const q = face(V(-0.12, 0.05, 1), V(0, hat ? -0.008 : 0.013, 0.09), hat ? V(0.97, 0.22, 0) : V(0.86, 0.5, 0), 0.075, -0.004)
        put('R', S.palming, q.W, q.y, q.palm, V(-0.6, -1, 0.2).applyQuaternion(yaw), [2, 20, 26, 20, 0.5, 20, 27, 20, -1, 21, 28, 21, -3, 23, 30, 22, ...(hat ? [12, 4, 2, 0, -2, -2] : [36, 6, 24, 12, 12, 14])])
      }
      if (S.akimbo > 0) for (const [k, s] of [['L', 1], ['R', -1]]) {
        const c = trunk.on(0.08, s * 78, 0.0165), y = V(0, -0.4, 0).add(V(-c.n.z * s, 0, c.n.x * s))
        put(k, S.akimbo, c.p.addScaledVector(y.clone().normalize(), -0.07), y, c.n.negate(), V(s * 0.85, 0.05, -0.5).applyQuaternion(yaw), [5, 16, 22, 14, 1, 15, 22, 14, -3, 16, 22, 14, -8, 18, 24, 15, 48, 10, 40, 8, 32, 6])
      }
      return all
    }

    /** The turn of a thing so that the hand on it points ahead and the thing itself stands straight. */
    upright(f, ahead) { return spun(heading(ahead) - heading(f.y)) }
    /** The highest point of the head, with the hair or the hat. */
    crown() {
      this.tall ??= max(0.125, boxOf(this.head).max.y)
      const p = this.skull.position.clone().applyMatrix4(this.body.matrixWorld)
      return p.setY(p.y + this.tall * this.skull.scale.x * this.frame.s)
    }
    /** Where a thing is while this person has it. */
    carry(good, hands, t, o) {
      const F = this.frame, sP = F.s
      const f = this.gripOn(good, hands[0], t)
      const how = good.how
      const W = v => v.clone().applyMatrix4(this.body.matrixWorld)
      const ahead = F.ahead
      if (hands.length > 1) {
        const d = how.size.z / 2 / sP
        const h = how.size.y / 2 / sP
        const to = Array.isArray(o.to) || o.to?.isObject3D ? vec(o.to) : W(new T.Vector3(0, 1.0 + F.rise + 0.2 * F.low + (o.to === 'up' ? 0.75 : o.to === 'out' ? 0.08 : 0), 0.165 + max(0, F.fore) * 0.6 + d + (o.to === 'out' ? 0.17 : 0)))
        if (F.kneeUp > 0 && !Array.isArray(o.to) && !o.to?.isObject3D) to.lerp(W(F.knees.L.K.clone().add(F.knees.R.K).multiplyScalar(0.5).add(new T.Vector3(0, 0.075 + h, -0.03))), F.kneeUp)
        const q = spun(heading(ahead) + (f.face ?? 0))
        const mid = how.box.getCenter(new T.Vector3()).multiplyScalar(how.s)
        if (h > 0.2) to.y += (h - 0.2) * 0.5 * sP
        return { p: to.sub(mid.applyQuaternion(q)), q }
      }
      const s = hands[0] === 'L' ? 1 : -1
      const arm = F.arm[hands[0]]
      const side = new T.Vector3(ahead.z, 0, -ahead.x).multiplyScalar(s)
      // Where the pose lifts the arm, the thing goes along; an arm that only hangs bends to carry it.
      const roof = Array.isArray(o.to) || o.to?.isObject3D ? 0 : good.g.grip?.roof ?? 0
      const lifted = roof ? 0 : how.kind === 'hang' || how.kind === 'bar' || o.low ? 1 : smooth(-0.43, -0.34, arm.A.y) * (1 - F.rest[hands[0]])
      const spots = { mouth: [0.02, 1.4, 0.3], out: [0.1, 1.2, 0.47], up: [0.16, 1.78, 0.2], chest: [0.06, 1.16, 0.24] }
      const spot = spots[o.to] ?? (how.kind === 'flat' ? [0.1, 1.09, 0.27] : how.kind === 'phone' ? [0.06, 1.23, 0.33] : good.g.grip?.roof ? [0.14, 1.07, 0.23] : [0.13, 1.07, 0.29])
      const base = W(new T.Vector3(spot[0] * s, spot[1] + F.rise + 0.05 * F.low, spot[2] + F.fore + 0.03 * F.low))
      if (F.kneeUp > 0 && !spots[o.to] && how.kind !== 'hang' && how.kind !== 'bar') { const K = F.knees[hands[0]].K; base.lerp(W(new T.Vector3(s * (abs(K.x) + 0.17), K.y + 0.02, K.z + 0.07)), F.kneeUp) }
      if (roof) {
        // An umbrella is held as high as it takes to have the cloth above the hair or the hat, also of somebody who stands
        // close, as long as the arm reaches that high.
        const most = W(new T.Vector3(0, 1.38 + F.rise, 0)).y, need = p => p.y + 0.06 - roof * how.s
        base.y = clamp(need(this.crown()), base.y, most)
        for (const q of this.st.people) if (q !== this && q.frame) {
          const p = q.crown(), up = need(p)
          base.y = lerp(base.y, max(base.y, up), smooth(0.9, 0.67, hypot(p.x - base.x, p.z - base.z)) * smooth(most + 0.1, most, up))
        }
      }
      // At a table the hand stays above it.
      const clear = b => {
        if (F.low > 0) for (const z of [0, 0.1, 0.2]) {
          const top = this.st.topAt(b.x + ahead.x * z, b.z + ahead.z * z, b.y + 0.3 * sP, b.y - 0.3 * sP, good.g)
          if (top !== null) b.y = max(b.y, top + 0.085 * sP)
        }
        return b
      }
      clear(base)
      let q
      if (how.kind === 'bar') q = arm.q.clone().multiply(f.q.clone().invert())
      else if (how.kind === 'hang') {
        q = spun(heading(o.to === 'out' ? side : ahead) - heading(f.along))
        // It swings from the hand with every step.
        if (F.walk > 0) q.premultiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(ahead.z, 0, -ahead.x), 0.09 * F.walk * sin(F.phase * PI * 2 - 0.9)))
      }
      else if (how.kind === 'flat' || how.kind === 'phone') {
        const e = how.kind === 'phone' ? 0 : how.level ? 0.02 : lerp(0.62, 0.2, o.to === 'out' ? 1 : 0)
        const eye = F.eye.clone().sub(base).normalize()
        const z = how.kind === 'phone' ? eye.multiplyScalar(f.y.y > 0.9 ? 0.95 : 0.45).addScaledVector(ahead, f.y.y > 0.9 ? -0.05 : -0.55).normalize() : new T.Vector3(0, cos(e), 0).addScaledVector(ahead, -sin(e))
        const y0 = how.kind === 'phone' ? new T.Vector3(0, 1, 0).addScaledVector(side, 0.06) : ahead.clone().addScaledVector(side, -0.3)
        const y = y0.addScaledVector(z, -y0.dot(z)).normalize()
        // The phone itself stands straight before the eyes, however the hand lies on it.
        q = quat(y.clone().cross(z), y, z)
        if (how.kind !== 'phone') q.multiply(f.q.clone().invert())
      } else {
        q = this.upright(f, ahead.clone().addScaledVector(side, -0.3).normalize())
        // A cup may turn in any direction, so it turns until the wrist is straight.
        if (!Array.isArray(o.to)) for (let n = 0; n < 3; n++) {
          const wrist = (o.to === 'mouth' ? F.mouth.clone().addScaledVector(F.face, 0.055 * sP).add(new T.Vector3(0, -0.03 * sP, 0)) : base).clone().sub(f.at.clone().multiplyScalar(how.s).applyQuaternion(q)).add(f.o.clone().applyQuaternion(q))
          const d = flatten(F.forearm(hands[0], wrist)), off = clamp(atan2(d.dot(side), d.dot(ahead)), -1.25, 0.35)
          q = this.upright(f, ahead.clone().multiplyScalar(cos(off)).addScaledVector(side, sin(off)))
        }
        if (o.to === 'mouth') {
          // The rim comes to the lips and the cup tips towards them.
          const to_ = F.face, tip = new T.Quaternion().setFromAxisAngle(new T.Vector3(to_.z, 0, -to_.x), -0.55)
          q.premultiply(tip)
          const r = min(how.size.x, how.size.z) / 2, top = (how.box.max.y * how.s)
          const rim = new T.Vector3(0, top - 0.004, 0).applyQuaternion(q).add(to_.clone().multiplyScalar(-r * 0.94).applyQuaternion(tip))
          return { p: F.mouth.clone().sub(rim), q }
        }
      }
      // From the spot of the grip to the thing itself.
      let stands = false
      const grip = f.at.clone().multiplyScalar(how.s).applyQuaternion(q)
      const loose = arm.W.clone().add(f.hook.clone().multiply(new T.Vector3(s, 1, 1)).multiplyScalar(sP).applyQuaternion(arm.q))
      if (how.kind === 'bar' && !spots[o.to] && F.down > 0) loose.lerp(W(this.outOfLegs(this.body.worldToLocal(loose.clone()), max(0.075, min(how.size.x, how.size.y, how.size.z) / 2 / sP + 0.035), new T.Vector3(s, 0, 0.3).normalize())), F.down)
      if (how.kind === 'hang' && !spots[o.to]) {
        // A bag hangs beside the leg, as far out as it is thick. Who sits lets it hang beside the seat, or stands it on the bench.
        const b = how.box, half = (abs(f.along.x) > 0.5 ? b.max.z - b.min.z : b.max.x - b.min.x) * how.s / 2, own = loose.clone().sub(this.body.getWorldPosition(new T.Vector3())).dot(side)
        loose.addScaledVector(side, max(0, 0.172 * sP + half - own) * smooth(-0.3, -0.45, arm.A.y))
        if (F.down > 0) loose.lerp(W(this.outOfLegs(this.body.worldToLocal(loose.clone()), half / sP + 0.02, new T.Vector3(s, 0, 0.25).normalize())), F.down)
        if (F.sit > 0) {
          const beside = W(new T.Vector3(s * (0.262 + half / sP), 1.36 + F.rise - 0.49, F.fore + 0.13)), low = b.min.y * how.s - grip.y
          for (const [i, k] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
            const v = beside.clone().addScaledVector(side, i * (half - 0.02)).addScaledVector(ahead, k * 0.1), top = this.st.topNear(v.x, v.z, this.body.matrixWorld.elements[13] + 0.7 * sP, -9, good.g)
            if (top !== null) beside.y = max(beside.y, top - low + 0.003)
          }
          loose.lerp(beside, F.sit)
          stands = F.sit > 0.02
        }
      }
      let p = (Array.isArray(o.to) || o.to?.isObject3D ? vec(o.to) : spots[o.to] ? base : lifted < 1 ? clear(base.lerp(loose, lifted)) : base.lerp(loose, lifted))
      for (const rr of this.reaches) {
        if (rr.s !== hands[0] || t < rr.at || rr.target === good.g || (rr.target.isPerson && rr.off.lengthSq() < 1e-6)) continue
        p.lerp(this.goalOf(rr, this.frame.sh[rr.s]), this.onWay(rr, t))
      }
      return { p: p.sub(grip), q, stands }
    }
    gripOn(good, side, t) {
      let f = null
      for (const k of good.grabs) if (k.who === this && k.s === side && k.f && (k.at <= t || !f)) f = k.f2 ?? k.f
      return f
    }
    /** Brings somebody to a spot in time. A walk they are already on is led there; turns that would undo it are dropped. */
    lead(to, r, from, until, hold) {
      this.moves = this.moves.filter(m => m.turnOnly === undefined || m.at < from - 0.35 || m.at > hold)
      const on = this.moves.filter(m => m.to && m.at < until && m.at + m.dur > from - 0.5).pop()
      if (on) (on.to = to.clone()), (on.turn = r / DEG), (on.dur = max(0.3, min(on.dur, until - on.at)))
      else {
        const me = this.spotAt(from), way = to.clone().sub(me.at), back = way.x * sin(r) + way.z * cos(r) < -0.05 && way.length() < 0.7, dur = max(0.3, until - from)
        const via = this.route(me.at, to, me.at.y, until) ?? [to], a = via.length > 1 ? hypot(via[0].x - me.at.x, via[0].z - me.at.z) : 0, b = via.length > 1 ? hypot(to.x - via[0].x, to.z - via[0].z) : 1, first = dur * a / (a + b)
        if (a) this.walk([via[0].x, me.at.y, via[0].z], from, first, { flow: 1 })
        this.walk([to.x, to.y, to.z], from + first, dur - first, { turn: r / DEG, back, late: !back && way.length() > 0.45, flow: a ? 2 : 0 })
      }
    }
    /** Can somebody stand here? */
    free(p, y, ahead) {
      if ([[0, 0], [0.16, 0], [-0.16, 0], [0, 0.16], [0, -0.16]].some(([x, z]) => this.st.topAt(p.x + x, p.z + z, y + 1.3, y + 0.14) !== null)) return false
      // The arms hang beside the body and need room too.
      return !ahead || ![[0.3, 0], [0.26, 0.12], [0.33, -0.06], [0.22, 0.16]].some(([q, f]) => [q, -q].some(w => this.st.topAt(p.x + ahead.z * w + ahead.x * f, p.z - ahead.x * w + ahead.z * f, y + 1.1, y + 0.6) !== null))
    }
    /** Can somebody walk there in a straight line, without going through furniture or people? */
    wayTo(from, to, y, t, more = 0) {
      const n = Math.ceil(hypot(to.x - from.x, to.z - from.z) / 0.14)
      for (let k = 1; k <= n; k++) { const x = lerp(from.x, to.x, k / n), z = lerp(from.z, to.z, k / n); if (this.st.topAt(x, z, y + 1.3, y + 0.2) !== null) return false }
      return !this.st.people.some(q => { if (q === this) return false; const b = q.spotAt(t).at, room = 0.44 * q.scale.y + more; return nearest(from, to, b) < min(room, hypot(from.x - b.x, from.z - b.z) - 0.02) })
    }
    /** The way there, around furniture and people: straight, or over one point in between. null when there is none. */
    route(from, to, y, t, more = 0) {
      if (this.wayTo(from, to, y, t, more)) return [to]
      const dx = to.x - from.x, dz = to.z - from.z, l = hypot(dx, dz) || 1
      let best = null
      for (const u of [0.5, 0.28, 0.72]) for (const q of [0.45, -0.45, 0.7, -0.7, 0.95, -0.95, 1.25, -1.25, 1.6, -1.6, 2, -2]) {
        const v = new T.Vector3(from.x + dx * u + (dz / l) * q, y, from.z + dz * u - (dx / l) * q), long = hypot(v.x - from.x, v.z - from.z) + hypot(to.x - v.x, to.z - v.z)
        if ((best && best.long <= long) || !this.free(v, y) || !this.wayTo(from, v, y, t, more) || !this.wayTo(v, to, y, t, more)) continue
        best = { long, v }
      }
      return best && [best.v, to]
    }
    /** Is there a door, a wall or a shelf between a shoulder and a point? `moving`: what stands somewhere else by then. */
    blocked(a, b, moving = []) {
      if (moving.length) {
        const d = b.clone().sub(a), far = d.length(), ray = new T.Raycaster(a, d.normalize(), 0, far)
        if (ray.intersectObjects(moving, false).length) return true
      }
      for (let k = 1; k < 16; k++) { const p = a.clone().lerp(b, k / 16); if (this.st.topAt(p.x, p.z, p.y + 1.2, p.y + 0.02) !== null) return true }
      return false
    }
    /**
     * Before anything is handed over: where the two stand, with which hand it is taken, and where the hands meet. Every
     * combination is tried and the one that is easiest for both is taken.
     */
    arrange(good, mine, deal) {
      if (deal.plan) return deal.plan
      const how = good.how, A = this.spotAt(deal.at), B = deal.taker.spotAt(deal.at)
      const who = A.sits && !B.sits ? 'B' : A.sits ? null : 'A'
      const size = (A.s + B.s) / 2, deep = deal.two ? how.size.z * 0.5 : 0
      const above = how.kind === 'wrap' ? (how.box.max.y - mine[0].f.at.y) * how.s : 0
      const sides = deal.two || deal.asked ? deal.hands : ['R', 'L'].filter(q => !deal.taker.busy(q, deal.at, good))
      const M0 = who === 'B' ? B : A
      let F0 = who === 'B' ? A : B, stand = [], came = 0
      const moving = this.st.movedAt(deal.at), across = (a, b) => [0.8, 1.45].some(h => { const p = a.clone().setY(a.y + h * size), d = b.clone().setY(b.y + h * size).sub(p), l = d.length(); return l > 0.01 && new T.Raycaster(p, d.normalize(), 0, l).intersectObjects(moving, false).length > 0 })
      // An open door is no place to stand in, and nobody walks through it.
      const clear = (from, at) => !moving.length || !([[0.24, 0], [0, 0.24], [0.17, 0.17], [0.17, -0.17]].some(([x, z]) => across(at.clone().add(new T.Vector3(-x, 0, -z)), at.clone().add(new T.Vector3(x, 0, z)))) || across(from, at))
      const look_ = () => {
      stand = [{ at: M0.at, cost: 0 }]
      if (who && deal.step !== false) {
        const to = heading(F0.ahead), now = heading(M0.at.clone().sub(F0.at))
        for (const base of [now, to]) for (const a of [-0.6, -0.3, 0, 0.3, 0.6]) for (const d of [0.84, 0.95, 1.06]) {
          const at = F0.at.clone().add(new T.Vector3(sin(base + a), 0, cos(base + a)).multiplyScalar(d * size + deep + F0.fore * F0.s * 0.5))
          at.y = M0.at.y
          const far = hypot(at.x - M0.at.x, at.z - M0.at.z)
          const mover_ = who === 'B' ? deal.taker : this
          if (far > 0.06 && this.free(at, at.y, flatten(F0.at.clone().sub(at))) && mover_.wayTo(M0.at, at, at.y, deal.at) && clear(M0.at, at)) stand.push({ at, cost: 0.14 + 0.16 * far, far })
        }
      }
      }
      look_()
      const gap_ = () => min(...stand.map(q => hypot(q.at.x - F0.at.x, q.at.z - F0.at.z))) - deep
      if (who === 'A' && !B.sits && deal.step !== false && gap_() > 1.14 * size) {
        // Something stands between them, like a counter: the other one comes up to it as well.
        const to = flatten(M0.at.clone().sub(F0.at)), was = F0, need = gap_() - 1.0 * size
        for (let d = 0.06; d <= min(need, 1.5) + 0.001; d += 0.06) {
          const at = was.at.clone().addScaledVector(to, d)
          if (!this.free(at, at.y, to) || !deal.taker.wayTo(was.at, at, at.y, deal.at)) break
          F0 = { ...was, at, ahead: to }
          came = d
        }
        if (came) look_()
      }
      const seen_ = this.st.keys.length ? this.st.view(clamp(deal.at, 0, this.st.length)) : null
      const cam = seen_ ? this.st.eye(seen_) : null, across_ = seen_ ? seen_.look.clone().sub(cam).setY(0).normalize() : null
      // How far to the side of the picture a point is: 0 is the middle, 0.5 the edge.
      const aside = p => { const d = p.clone().sub(seen_.look); return abs(d.x * across_.z - d.z * across_.x) / seen_.wide }
      const ago = max(-1, ...good.steps.filter(z => (z.kind === 'take' || z.kind === 'got') && z.at < deal.at - deal.out).map(z => z.at + 0.35), ...good.grabs.filter(q => q.who === this && q.upAt && q.at < deal.at).map(q => q.upAt))
      const time = max(0.3, deal.at - deal.out - 0.05 - max(ago, 0))
      let best = null
      const shut = new Map()
      const solid = (z, g, m) => { const key = `${z === null}${z.at.x.toFixed(2)},${z.at.z.toFixed(2)}${g}${m.x.toFixed(1)},${m.z.toFixed(1)}`; if (!shut.has(key)) shut.set(key, this.blocked(z.shoulder(g), m, moving)); return shut.get(key) }
      for (const q of stand) {
        const P = { ...M0, at: q.at }
        // Whoever stands turns to the other one; whoever sits only turns the chest.
        P.ahead = who ? flatten(F0.at.clone().sub(q.at)) : M0.ahead
        const swing = who ? abs(atan2(sin(heading(P.ahead) - M0.r), cos(heading(P.ahead) - M0.r))) : 0
        // Nobody races there.
        const hurry = q.far ? max(0, q.far / time - 1.3) * 1.2 : 0
        let Q = F0
        if (!F0.sits) Q = { ...F0, ahead: flatten(q.at.clone().sub(F0.at)) }
        const [G, R] = who === 'B' ? [Q, P] : [P, Q]
        const line = R.at.clone().sub(G.at), sh = [G, R].map(z => z.at.y + (1.36 + z.rise) * z.s).sort((a, b) => a - b)
        const across = new T.Vector3(line.z, 0, -line.x).normalize()
        for (const side of sides.length ? sides : ['R']) for (const u of [0.34, 0.42, 0.5, 0.58, 0.66]) for (const v of [-0.26, -0.13, 0, 0.13, 0.26]) for (const down of F0.sits || M0.sits ? [0.02, 0.09, 0.16, 0.24, 0.32, 0.4, 0.48, 0.56] : [0.02, 0.09, 0.16, 0.24, 0.32, 0.4]) {
          const m = G.at.clone().addScaledVector(line, u).addScaledVector(across, v)
          m.y = lerp(sh[0], sh[1], 0.35) - (down + (how.kind === 'hang' ? 0.1 : 0)) * size
          let cost = q.cost + hurry + 0.12 * swing
          for (const g of mine) cost += strain(G, g.s, m) / mine.length
          for (const g of deal.two ? ['L', 'R'] : [side]) cost += strain(R, g, m) / (deal.two ? 2 : 1)
          if (best && cost > best.cost) continue
          const wall = solid({ ...G, shoulder: g => shoulderOf(G, g) }, mine[0].s, m) || solid({ ...R, shoulder: g => shoulderOf(R, g) }, side, m)
          if (wall) cost += 5
          // Nobody stands between the camera and the other one's face, or the hands.
          const faceOf = z => z.at.clone().addScaledVector(z.ahead, (z.fore + 0.05) * z.s)
          if (cam) for (const [near, seen, much] of [[G, faceOf(R), 15], [R, faceOf(G), 9], [G, m, 13], [R, m, 9]]) {
            const l = seen.clone().sub(cam).setY(0), n = near.at.clone().addScaledVector(near.ahead, near.fore * near.s).sub(cam).setY(0), along = n.dot(l) / l.lengthSq()
            if (along > 0.1 && along < 0.98) cost += max(0, 0.33 - n.addScaledVector(l, -along).length()) * much
          }
          // It happens inside the picture.
          if (cam) cost += max(0, aside(m) - 0.24) * 9 + max(0, aside(G.at) - 0.42) * 4 + max(0, aside(R.at) - 0.42) * 4
          // Never in front of a face, neither for the two nor for the camera.
          for (const z of [G, R]) {
            const face = z.at.clone().addScaledVector(z.ahead, (z.fore + 0.1) * z.s).setY(z.at.y + (1.62 + z.rise) * z.s)
            for (const up of [0, above * 0.6, above]) {
              const x = m.clone().setY(m.y + up)
              cost += max(0, 0.29 * z.s - face.distanceTo(x)) * 14
              if (cam) { const l = face.clone().sub(cam), n = x.sub(cam), u1 = n.dot(l) / l.lengthSq(); if (u1 < 1) cost += max(0, 0.25 - n.addScaledVector(l, -u1).length()) * 17 }
            }
          }
          if (!best || cost < best.cost) best = { cost, m, side, q, P, G, R, wall }
        }
      }
      const plan = (deal.plan = { m: best.m, G: best.G, R: best.R, cost: best.cost, wall: best.wall })
      if (!deal.two) (deal.hands[0] = best.side), deal.grabs?.forEach(g => (g.s = best.side))
      // The step, and the turn, come before the arm.
      const mover = who === 'B' ? deal.taker : this, ready = who === 'B' ? deal.at - 0.75 : deal.at - deal.out - 0.05
      const lifted = max(0, ago)
      if (who && best.q.far) {
        const sec = clamp(0.4 + 0.65 * best.q.far, 0.45, 1.6), from = max(lifted, ready - sec)
        const lack = lifted + sec * 0.75 - ready
        if (lack > 0.12) this.st.hurried.push(`at ${deal.at.toFixed(1)} s something is handed over, but there is too little time to get there (${best.q.far.toFixed(1)} m${ago > 0.4 ? ', after picking it up' : ''}). Do it ${lack.toFixed(1)} s later, let them start closer, or put it into the next scene.`)
        mover.lead(best.q.at, heading(best.P.ahead), max(from, mover.freeFrom(from)), max(from + 0.35, ready + 0.1), deal.end + 0.2)
      } else if (who && abs(atan2(sin(heading(best.P.ahead) - M0.r), cos(heading(best.P.ahead) - M0.r))) > 0.3) mover.face_(heading(best.P.ahead), ready, lifted)
      const still = who === 'B' ? this : deal.taker
      if (came > 0.08) {
        const sec = clamp(0.4 + 0.65 * came, 0.45, 1.4)
        still.lead(F0.at, heading(best.R.ahead), max(0, deal.at - 0.7 - sec), max(0.35, deal.at - 0.7), deal.end + 0.2)
      } else if (!F0.sits) {
        const r = heading(who === 'B' ? best.G.ahead : best.R.ahead)
        if (abs(atan2(sin(r - F0.r), cos(r - F0.r))) > 0.3) still.face_(r, deal.at - 0.6, 0)
      }
      return plan
    }
    /** Held out to the other one: between them, a little below the chest, in line with the arm. */
    holdOut(good, mine, deal) {
      const plan = this.arrange(good, mine, deal)
      const { G: A, R: B } = plan
      const how = good.how, f = gripNow(mine[0])
      const to = flatten(B.at.clone().sub(A.at)), m = plan.m.clone()
      if (deal.two) {
        const q = spun(heading(to) + (f.face ?? 0))
        return { p: m.setY(m.y - 0.02).sub(how.box.getCenter(new T.Vector3()).multiplyScalar(how.s).applyQuaternion(q)), q }
      }
      const side = new T.Vector3(to.z, 0, -to.x)
      const arm = flatten(m.clone().sub(A.at.clone().addScaledVector(new T.Vector3(A.ahead.z, 0, -A.ahead.x), (mine[0].s === 'L' ? 0.155 : -0.155) * A.s).addScaledVector(A.ahead, A.fore * A.s)))
      let q
      if (how.kind === 'hang') q = spun(heading(side) - heading(f.along))
      else if (how.kind === 'flat' || how.kind === 'phone') {
        const z = new T.Vector3(0, 1, 0).addScaledVector(to, 0.22).normalize()
        const y1 = arm.clone().addScaledVector(z, -arm.dot(z)).normalize()
        const fq = how.kind === 'phone' ? mine[0].f.q : f.q
        q = quat(y1.clone().cross(z), y1, z).multiply(fq.clone().invert())
      } else if (how.kind === 'bar') {
        const z = new T.Vector3(0, -1, 0)
        q = quat(arm.clone().cross(z), arm, z).multiply(f.q.clone().invert())
      } else q = this.upright(f, arm)
      const centre = how.box.getCenter(new T.Vector3()).multiplyScalar(how.s)
      if (how.kind === 'wrap') {
        centre.y = f.at.y * how.s
        q = this.upright(f, foreDir({ ...A, shoulder: g => shoulderOf(A, g) }, mine[0].s, m))
        // A bunch of flowers leans to the outside, so that both see each other over it.
        const tall = smooth(0.16, 0.3, (how.box.max.y - f.at.y) * how.s)
        if (tall > 0) q.premultiply(new T.Quaternion().setFromAxisAngle(to, (mine[0].s === 'L' ? -1 : 1) * 0.45 * tall))
      }
      if (how.kind === 'hang' || how.kind === 'bar' || how.kind === 'tips') centre.copy(f.at).multiplyScalar(how.s)
      return { p: m.sub(centre.applyQuaternion(q)), q }
    }
    /** Standing on a point or on top of a thing. */
    setDown(good, place, at, mine, o) {
      const me = this.spotAt(at), how = good.how
      let p
      if (place?.isObject3D) {
        const b = new T.Box3().setFromObject(place)
        const c = b.getCenter(new T.Vector3()), h = b.getSize(new T.Vector3())
        const near = me.at.clone().addScaledVector(me.ahead, 0.45)
        const ix = max(0, h.x / 2 - 0.13), iz = max(0, h.z / 2 - 0.13)
        p = new T.Vector3(clamp(near.x, c.x - ix, c.x + ix), b.max.y, clamp(near.z, c.z - iz, c.z + iz))
      } else p = vec(place)
      const f = gripNow(mine[0])
      const arm = flatten(p.clone().sub(me.shoulder(mine[0].s)))
      let q
      if (o.turn !== undefined) q = spun(o.turn * DEG)
      else if (mine.length > 1) q = spun(heading(me.ahead) + (f.face ?? 0))
      else if (how.level) q = spun(heading(arm) - heading(f.y))
      else if (how.kind === 'flat' || how.kind === 'phone') {
        const z = Y.clone()
        q = quat(arm.clone().cross(z), arm, z).multiply(f.q.clone().invert())
      } else if (how.kind === 'hang') q = spun(heading(me.ahead) - heading(f.along))
      else if (how.kind === 'bar') q = spun(me.r)
      else q = this.upright(f, arm)
      // Its lowest point is what stands there.
      let low = 1e9
      const b = how.box
      for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) low = min(low, new T.Vector3(x, y, z).multiplyScalar(how.s).applyQuaternion(q).y)
      return { p: p.setY(p.y - low + 0.001), q }
    }
    /** The arm goes out to put something down only when they are up and face the place. */
    inTime(good, down) {
      const z = down.step, v = down.place && down.place.clone()
      if (!z) return
      let ready = z.at
      for (let t = z.at; t < down.at + 1.2; t += 0.05) {
        const me = this.spotAt(t), d = flatten(v.clone().sub(me.at))
        if (d.dot(me.ahead) > 0.55) break
        ready = t + 0.05
      }
      const dur = clamp(down.at - ready, min(0.6, down.dur), down.dur), late = ready + dur - down.at
      if (ready - z.at < 0.02) return
      const next = min(1e9, ...[...this.st.goods.values()].flatMap(g => g.grabs).filter(q => q.who === this && q.at > down.at + 0.05).map(q => q.at - 0.7))
      if (late > 0) {
        const by = min(late, max(0, next - down.at))
        for (const q of good.steps) if (q.kind === 'lay' && q.at > down.at && q.at < down.at + 0.2) q.at += by
        down.at += by
        for (const q of down.mine) q.until += by
        if (late > 0.3) this.st.hurried.push(`at ${(down.at - by).toFixed(1)} s something is put down, but they still have to turn round for it. Do it ${late.toFixed(1)} s later.`)
      }
      down.dur = min(dur, down.at - z.at)
      z.at = down.at - down.dur
      z.dur = down.dur
      good.steps.sort((a, b) => a.at - b.at)
    }
    /** Chooses how this hand goes on the thing, closes the fingers on it, and how far the body has to bend for it. */
    settleGrab(good, k) {
      if (k.way === 'take' && good.grabs.find(g => g.who === this && g.at === k.at) === k) this.goTo(good, k)
      if (k.down?.place && good.grabs.find(g => g.down === k.down) === k) this.goTo(good, k, k.down)
      if (k.way === 'take' || k.way === 'get') this.armsDown(max(0, k.at - 0.25))
      const how = good.how, me = this.spotAt(k.at), sg = k.s === 'L' ? 1 : -1
      // Where the thing is and how it is turned when the hand arrives.
      const joins = k.way === 'also' || k.way === 'change'
      // A hand that joins finds the thing where the first one has it.
      const now_ = k.at - (k.way === 'change' ? 0.04 : 0)
      if (joins) this.goHome(), this.solve(now_)
      const P = joins ? good.poseAt(now_, good.restAt(now_)) : k.way === 'meet' ? good.steps[0].pose(k.at) : k.way === 'get' ? k.from[0].who.holdOut(good, k.from, k.deal) : k.way === 'take' ? this.st.poseOf(good, k.at) : { p: me.at.clone().addScaledVector(me.ahead, 0.4).setY(me.at.y + 1), q: spun(me.r - (how.kind === 'hang' ? heading(how.along) : 0)) }
      const inv = P.q.clone().invert()
      const local = v => v.clone().applyQuaternion(inv)
      const world = v => v.clone().multiplyScalar(how.s).applyQuaternion(P.q).add(P.p)
      const sh = me.shoulder(k.s)
      const c0 = world(how.at)
      const arm = how.kind === 'wrap' && k.way !== 'hold' ? foreDir(me, k.s, c0) : flatten(c0.clone().sub(sh))
      const right = new T.Vector3(me.ahead.z, 0, -me.ahead.x) // towards their left hand (+x)
      const medial = right.clone().multiplyScalar(-sg)
      const other = k.from ? k.from.flatMap(q => (q.f ? handOnThing(gripNow(q), q.who.spotAt(k.at).s, how) : [])) : null
      const O = { scale: me.s }
      let X, z
      const h = how.box.max.y - how.box.min.y
      if (k.make) k.f = k.make()
      else if (how.kind === 'sides' || k.both) {
        // Two hands: on the two faces that look sideways.
        const lx = local(right)
        const ax = abs(lx.x) > abs(lx.z) ? new T.Vector3(Math.sign(lx.x), 0, 0) : new T.Vector3(0, 0, Math.sign(lx.z))
        const out = ax.clone().multiplyScalar(sg)
        const b = how.box, mid = b.getCenter(new T.Vector3())
        const half = b.getSize(new T.Vector3()).multiplyScalar(0.5)
        const to = local(me.ahead)
        const depth = abs(to.x) > abs(to.z) ? half.x : half.z
        O.at = mid.clone().add(new T.Vector3(out.x * half.x, 0, out.z * half.z))
        O.at.addScaledVector(new T.Vector3(to.x, 0, to.z).normalize(), -depth * (k.deal || k.gives ? 0.42 : 0.18))
        O.at.y = b.min.y + h * (k.way === 'get' ? 0.5 : k.way === 'take' && P.p.y < me.at.y + 0.3 ? 0.66 : 0.34)
        z = out.clone().negate()
        X = Y.clone().addScaledVector(to, -0.5).normalize()
        O.close = 'wrap'
        O.cy = 0.066
        k.f = fit(good, k.s, X, z, O)
        k.f.face = -heading(new T.Vector3(ax.z, 0, -ax.x).negate())
        k.f.face = Math.round(k.f.face / (PI / 2)) * (PI / 2)
      } else if (how.kind === 'flat') {
        // At the edge that is nearest: fingers under it, the thumb on top.
        const N = how.along.clone()
        const up = k.way === 'hold' ? (local(Y).dot(N) < -0.2 ? -1 : 1) : local(Y).dot(N) < 0 ? -1 : 1
        N.multiplyScalar(up)
        const b = how.box, mid = how.at.clone(), half = b.getSize(new T.Vector3()).multiplyScalar(0.5)
        const want = local(arm)
        let best = null
        for (const a of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
          const d = new T.Vector3(...a)
          if (abs(d.dot(N)) > 0.5) continue
          const v = d.dot(want)
          if (!best || v > best.v) best = { v, d }
        }
        const y = best.d
        const ext = abs(half.dot(y))
        O.at = mid.clone().addScaledVector(y, -ext)
        O.close = 'flat'
        // Small things sit between the tips, big ones deep in the hand.
        O.cy = lerp(0.118, 0.086, smooth(0.03, 0.08, ext * how.s))
        z = N
        X = k.s === 'L' ? y.clone().cross(z).negate() : y.clone().cross(z)
        k.f = fit(good, k.s, X, z, { ...O, others: other ? toHand(other, O.at, how, X, z, k.s, me.s) : [] })
      } else if (how.kind === 'phone') {
        // It lies in the fingers with the screen free, the thumb along its edge.
        const N = new T.Vector3(0, 0, 1)
        const read = () => {
          // Slantwise over the back, the tips around the far edge.
          const y = new T.Vector3(sg * 0.74, 0.67, 0)
          return fit(good, k.s, k.s === 'L' ? y.clone().cross(N).negate() : y.clone().cross(N), N, { scale: me.s, close: 'flat', at: new T.Vector3(0, -0.018, 0), cy: 0.088 })
        }
        {
          // At its lower or nearest edge. Before the eyes it lies slantwise in the hand, for putting down it goes back.
          const y = local(arm)
          const along = k.way === 'hold' || abs(y.y) > abs(y.x) ? new T.Vector3(0, k.way === 'hold' ? 1 : Math.sign(y.y), 0) : new T.Vector3(Math.sign(y.x), 0, 0)
          z = k.way !== 'hold' && local(Y).dot(N) < -0.3 ? N.clone().negate() : N
          X = k.s === 'L' ? along.clone().cross(z).negate() : along.clone().cross(z)
          O.close = 'flat'
          O.at = along.clone().multiplyScalar(along.y ? -0.078 : -0.037)
          O.cy = along.y ? 0.09 : 0.094
          k.f2 = read()
          k.back = true
        }
        k.f = fit(good, k.s, X, z, { ...O, others: other ? toHand(other, O.at, how, X, z, k.s, me.s) : [] })
      } else if (how.kind === 'hang' || how.kind === 'bar') {
        const ax = how.along.clone()
        const wantT = medial.clone().add(me.ahead)
        if (ax.clone().applyQuaternion(P.q).dot(wantT) < 0) ax.negate()
        X = ax
        const y = local(k.way === 'get' ? arm.clone().addScaledVector(Y, -0.25) : k.way === 'hold' ? new T.Vector3(0, -1, 0) : new T.Vector3(0, -0.8, 0).addScaledVector(arm, 0.6))
        y.addScaledVector(ax, -y.dot(ax)).normalize()
        z = k.s === 'L' ? y.clone().cross(X) : X.clone().cross(y)
        O.close = 'wrap'
        O.at = how.at.clone()
        // Room for two fists on one handle.
        if (k.way === 'get') O.at.addScaledVector(ax, -0.043 / how.s)
        k.f = fit(good, k.s, X, z, O)
        k.f.along = how.along.clone()
        k.f.free = how.kind === 'hang'
      } else if (how.kind === 'tips') {
        // It dangles from thumb and finger; who gets it holds the hand open under it and closes it.
        const N = how.along.clone(), into = k.way === 'get'
        z = local(Y).multiplyScalar(into ? 1 : -1)
        const y = into || abs(N.dot(z)) > 0.8 ? local(arm) : N.multiplyScalar(N.dot(local(arm)) < 0 ? -1 : 1)
        y.addScaledVector(z, -y.dot(z)).normalize()
        X = k.s === 'L' ? y.clone().cross(z).negate() : y.clone().cross(z)
        O.close = into ? 'wrap' : 'top'
        O.at = into ? new T.Vector3((how.box.min.x + how.box.max.x) / 2, lerp(how.box.min.y, how.box.max.y, 0.2), 0) : how.at.clone()
        if (into) O.cy = 0.082
        else (O.cy = 0.1), (O.cz = 0.046)
        k.f = fit(good, k.s, X, z, O)
        if (into) {
          // Then the keys hang from thumb and finger again.
          const z2 = new T.Vector3(0, -1, 0), y2 = N.clone().multiplyScalar(N.dot(local(me.ahead)) < 0 ? -1 : 1)
          k.f2 = fit(good, k.s, k.s === 'L' ? y2.clone().cross(z2).negate() : y2.clone().cross(z2), z2, { scale: me.s, close: 'top', at: how.at.clone(), cy: 0.1, cz: 0.046 })
        }
      } else {
        // Round and standing: the palm at its side, the fingers around the front, the thumb around the back.
        X = Y.clone()
        const low = c0.y < me.at.y + 0.92 * me.s
        const y = local(k.way === 'hold' ? me.ahead.clone().addScaledVector(medial, 0.3) : arm).setY(0).normalize()
        z = how.palm && !how.round ? how.palm.clone() : k.s === 'L' ? y.clone().cross(X) : X.clone().cross(y)
        O.close = 'wrap'
        const deep = k.way === 'take' && c0.y < me.at.y + 0.45 * me.s
        const own = good.g.grip?.at
        if (deep && h * how.s > 0.16) how.at.y = own ? own[1] + min(0.035, h * 0.1) / how.s : how.box.min.y + h * 0.55
        O.lean = k.way === 'hold' ? 7 : deep ? 38 : low ? 12 : 4
        O.at = how.at.clone()
        const room = h * how.s
        if (k.way === 'get') O.at.y = min(how.box.max.y - 0.03 / how.s, gripNow(k.from[0]).at.y + min(0.05, room * 0.36) / how.s)
        const given = good.grabs.some(q => q.from?.includes(k))
        if (given) O.at.y = max(how.box.min.y + 0.026 / how.s, O.at.y - min(0.03, room * 0.2) / how.s)
        // Something small on the ground is taken from above, by its rim.
        // A cup is taken around its side, the arm coming down to it from above.
        if (deep && how.open) (O.at.y = max(O.at.y, how.box.min.y + min(0.055 / how.s, h * 0.62)))
        else if (deep && h * how.s < 0.17) {
          O.close = 'top'
          O.lean = 0
          O.at.y = how.box.max.y - min(0.03 / how.s, h * 0.35)
          z = Y.clone().negate()
          X = k.s === 'L' ? y.clone().cross(z).negate() : y.clone().cross(z)
          k.above = true
        }
        k.f = fit(good, k.s, X, z, { ...O, others: other ? toHand(other, O.at, how, X, z, k.s, me.s) : [] })
        if (k.above) {
          const z2 = k.s === 'L' ? y.clone().cross(Y) : Y.clone().cross(y)
          k.f2 = fit(good, k.s, Y.clone(), z2, { scale: me.s, close: 'wrap', lean: 6, at: how.at.clone() })
        }
      }
      if (k.way === 'take' && how.kind === 'wrap' && O.lean > 20) k.f2 = fit(good, k.s, X, z, { ...O, lean: 6, cy: undefined })
      // A flat thing that lies on something: its near edge comes up first (and goes down last), so the fingers fit under it.
      if ((how.kind === 'flat' || how.kind === 'phone') && !k.both) {
        const ext = 2 * abs(how.box.getSize(new T.Vector3()).multiplyScalar(0.5).dot(k.f.y)) * how.s
        const tipped = Q => {
          const y = k.f.y.clone().applyQuaternion(Q.q), far = k.f.at.clone().multiplyScalar(how.s).applyQuaternion(Q.q).add(Q.p).addScaledVector(y, ext)
          if (abs(y.y) > 0.3) return Q
          const turn = new T.Quaternion().setFromAxisAngle(new T.Vector3(y.z, 0, -y.x).normalize(), Math.asin(min(0.5, 0.03 * me.s / ext)))
          return { p: Q.p.clone().sub(far).applyQuaternion(turn).add(far), q: Q.q.clone().premultiply(turn) }
        }
        if (k.way === 'take') {
          const Q = tipped(P)
          if (Q !== P) good.steps.push({ at: k.at - 0.24, dur: 0.26, kind: 'tip', pose: () => Q })
        }
        if (k.down) {
          const flatly = k.down.pose()
          const step = good.steps.find(q => q.pose === k.down.pose)
          const Q = tipped(flatly)
          if (step && Q !== flatly) {
            step.pose = k.down.pose = () => Q
            good.steps.push({ at: k.until + 0.03, dur: 0.16, kind: 'lay', pose: () => flatly })
          }
        }
        good.steps.sort((a, b) => a.at - b.at)
      }
      if (k.down && good.grabs.find(g => g.down === k.down) === k && (how.kind === 'tips' || good.g.userData.falls) && !(k.o.stand ?? false) && !k.down.worn) {
        // Keys and flowers do not stand by themselves: they tip over when the fingers let go.
        const Q = k.down.pose(), side = how.kind === 'tips' ? new T.Vector3(1, 0, 0).applyQuaternion(Q.q) : new T.Vector3(me.ahead.x, 0, me.ahead.z).normalize(), dots = dotsOf(good.g)
        const lowest = q => dots.reduce((y, v) => min(y, v.clone().multiplyScalar(how.s).applyQuaternion(q).y), 1e9), floor_ = Q.p.y + lowest(Q.q), mid = how.box.getCenter(new T.Vector3()).multiplyScalar(how.s)
        let flat = null
        // The way it lies lowest is the way it really lies: a bunch of flowers on its head and its stalks.
        for (let a = 70; a <= 124; a += 3) {
          const q = Q.q.clone().premultiply(new T.Quaternion().setFromAxisAngle(side, (how.kind === 'tips' ? -a : a) * DEG)), y = lowest(q), h = mid.clone().applyQuaternion(q).y - y
          if (!flat || h < flat.h) flat = { h, q, p: Q.p.clone().setY(floor_ - y + 0.001) }
        }
        good.steps.push({ at: k.until - 0.02, dur: 0.3, kind: 'lay', pose: () => flat })
        good.steps.sort((a, b) => a.at - b.at)
      }
      // Once the other hand is gone the fingers close all the way.
      if (other && how.kind !== 'sides' && !k.both) k.f.alone = { ...fit(good, k.s, X, z, { ...O, cy: k.f.hook.y }) }
      // The way there.
      const wristAt = (Q, from, g = k.f) => {
        if (!g.free) return g.o.clone().applyQuaternion(Q.q).add(Q.p)
        const c = g.at.clone().multiplyScalar(how.s).applyQuaternion(Q.q).add(Q.p)
        return c.addScaledVector(c.clone().sub(from).normalize(), -g.hook.y * me.s)
      }
      const wrist = wristAt(P, sh)
      const far = wrist.distanceTo(sh)
      k.dur ??= k.way === 'get' ? clamp(0.36 + 0.55 * far, 0.55, 0.75) : clamp(0.45 + 0.62 * far, 0.6, 1)
      if (k.way !== 'hold' && !joins) k.upAt = this.bendFor(wrist, sh, me, k.at - k.dur, k.at, k.way === 'get' ? k.deal.end : k.at + 0.12, 0.7, k.both ? 0 : -sg, good.g, k.s)
      if (k.down) {
        if (k.down.place && k.down.mine?.[0] === k) this.inTime(good, k.down)
        const m2 = this.spotAt(k.down.at), w = wristAt(k.down.pose(), m2.shoulder(k.s), gripNow(k))
        this.bendFor(w, m2.shoulder(k.s), m2, k.down.at - k.down.dur, k.down.at, k.until + 0.1, 0.7, k.both ? 0 : -sg, good.g, k.s)
      }
      if (k.gave) {
        const Q = k.gave.pose(), m2 = this.spotAt(k.gave.end), w = wristAt(Q, m2.shoulder(k.s), gripNow(k)) // the pose first: it may add a step
        this.bendFor(w, m2.shoulder(k.s), m2, k.gave.at, k.gave.at + k.gave.dur, k.gave.end + 0.05, 0.7, k.both ? 0 : -sg, good.g, k.s)
      }
    }
    /** Before something is taken it has to be in front, an arm's length away. Whoever stands steps up and turns to it. */
    goTo(good, k, down = null) {
      if (k.o.step === false) return
      const when = down ? down.at : k.at, me = this.spotAt(when)
      if (me.sits || me.rise < -0.3) return
      const p = down ? down.place.clone() : this.st.placeOf(good, k.at), how = good.how, s = me.s
      const mid_ = how.box.getCenter(new T.Vector3()).multiplyScalar(how.s), thing = p.clone().add(down ? new T.Vector3(0, mid_.y, 0) : mid_.applyQuaternion(this.st.poseOf(good, k.at).q))
      const v = new T.Vector3(thing.x - me.at.x, 0, thing.z - me.at.z), d = v.length() / s
      const height = (thing.y - me.at.y) / s, shelf = height > 0.2 && height < 0.66, low = height < 0.5 && !shelf, half = k.both ? (min(how.size.x, how.size.z) / 2) / s : 0
      const best = down?.worn ? 0.58 : shelf ? 0.5 + half * 0.6 : low ? 0.33 + half * 0.55 : 0.44 + half, away = atan2(sin(heading(v) - me.r), cos(heading(v) - me.r))
      // At a low table they keep back, so that the knees find room in front of it.
      const near = down?.worn ? 0.44 : shelf ? 0.42 : low ? 0.27 : 0.24
      if (abs(away) < 0.45 && d > near + (low ? half * 0.55 : half) && d < (low ? 0.42 + half * 0.55 : (down?.worn ? 0.68 : 0.55) + half)) return
      // The spot from where it is easiest, as close as possible to where they are now.
      let to = null
      for (let q = 0; q < 24; q++) {
        const a = (q / 24) * PI * 2, at = new T.Vector3(thing.x - sin(a) * best * s, me.at.y, thing.z - cos(a) * best * s)
        const far = hypot(at.x - me.at.x, at.z - me.at.z), swing = abs(atan2(sin(a - me.r), cos(a - me.r)))
        if (far > 0.05 && !this.free(at, at.y)) continue
        // Never over the thing itself: they turn round and stand on the near side.
        const cost = far + 0.12 * swing + (far > 0.05 && nearest(me.at, at, thing) < min(0.27 * s, d * s) - 0.02 ? 3 : 0)
        if (!to || cost < to.cost) to = { cost, at, a, far }
      }
      if (!to) return
      // The hand comes from its own side.
      const side = k.both ? 0 : (k.s === 'L' ? -0.1 : 0.1) * s
      to.at.x += cos(to.a) * side
      to.at.z -= sin(to.a) * side
      const sec = clamp(0.35 + 0.65 * to.far, 0.4, 1.6), end = when - (low || shelf ? 1.05 : (k.dur ?? 0.8) * 0.8), soon = max(0, this.freeFrom(when), down ? (k.upAt ?? k.at + 0.3) : 0)
      const lack = soon + sec * 0.75 - end
      if (to.far > 0.3 && lack > 0.12) this.st.hurried.push(`at ${k.at.toFixed(1)} s something is taken, but the way there (${to.far.toFixed(1)} m) needs ${lack.toFixed(1)} s more. Take it later or let them stand next to it from the start.`)
      if (to.far > 0.08) this.lead(to.at, to.a, max(soon, end - sec), max(soon + 0.3, end), when + 0.3)
      else this.face_(to.a, max(soon + 0.3, end), soon)
    }
    /** The back, the hips and the shoulder bring the hand where the arm alone does not reach. */
    bendFor(w, sh, me, a, b, c, d, side = 0, but = null, hand = null) {
      const far = hypot(w.x - sh.x, w.z - sh.z) / me.s, down = (sh.y - w.y) / me.s, y = (w.y - me.at.y) / me.s
      // The chest turns towards what lies beside.
      const v = w.clone().sub(me.at), away = atan2(v.x * me.ahead.z - v.z * me.ahead.x, max(0.05, v.dot(me.ahead)))
      const turn = clamp((away / DEG) * 0.5, -28, 28) + side * clamp((far - 0.36) * 60, 0, 13)
      let lean = down > 0.04 ? leanFor(far, down) : far > 0.5 ? 8 : 0, legs = null, kneels = false
      const from = BASE.hy + me.rise, knelt = this.lowAt(b) === 'kneel', up = !me.sits && (me.rise > -0.45 || knelt) && down > 0.04
      // The steps come first and the bending after them, or the legs would pass through each other.
      const walk = this.moves.filter(m => m.to && m.at < b && m.at + m.dur > a).pop()
      if (walk) a = min(b - 0.3, max(a, walk.at + walk.dur - 0.06))
      // How far ahead the edge of a low table is.
      let ledge = null
      if (up && y < 0.66) for (let z = 0.06; z < 0.56 && ledge === null; z += 0.04) if ([-0.14, 0.14].some(q => { const v = me.at.clone().addScaledVector(new T.Vector3(me.ahead.z, 0, -me.ahead.x), q * me.s).addScaledVector(me.ahead, z * me.s); return this.st.boardAt(v.x, v.z, me.at.y + 0.62 * me.s, me.at.y + 0.2) })) ledge = max(0.06, z - 0.04)
      if (ledge !== null) {
        // The back bends and the knees give way only as far as there is room for them.
        const kneeAt = l => { const A = new T.Vector3(0, l.hy - 0.055, l.hz), C = new T.Vector3(0, 0.085, 0); return bend(A, C, 0.4, 0.385, new T.Vector3(0, 0.12, 1)).z }
        lean = 99
        for (let hy = from - 0.06; hy > 0.4; hy -= 0.05) for (let hz = -0.04; hz > -0.3; hz -= 0.04) {
          const l = { hy, hz: me.fore + hz, knee: 14, fLx: 0.12, fRx: 0.12 }
          if (kneeAt(l) > ledge - 0.09) continue
          const v = leanFor(far - l.hz + me.fore, down - (from - hy)) + (from - hy) * 14
          if (v < lean) (lean = v), (legs = l)
        }
        legs ??= { hy: from - 0.06, hz: me.fore - 0.1, knee: 14 }
        lean = leanFor(far - legs.hz + me.fore, down - (from - legs.hy))
      } else if (up && y < 0.5) {
        const f = knelt || side > 0 ? 'L' : 'R'
        // Where a low table stands there is no room for a knee: both feet stay back.
        const right = new T.Vector3(me.ahead.z, 0, -me.ahead.x)
        const tight = [-0.14, 0.14].some(q => [0.2, 0.32, 0.44].some(z => { const v = me.at.clone().addScaledVector(right, q * me.s).addScaledVector(me.ahead, z * me.s); return this.st.boardAt(v.x, v.z, me.at.y + 0.6 * me.s, me.at.y + 0.07, but) }))
        kneels = !!side && !tight
        for (let u = 0; u <= 1.001; u += 0.125) {
          legs = kneels ? Object.fromEntries(Object.keys(KNEE[f]).map(k => [k, lerp(KNEE[f][k], HEEL[f][k], u)])) : { ...SQUAT, hy: lerp(SQUAT.hy, 0.32, u) }
          lean = leanFor(far - legs.hz + me.fore, down - (from - legs.hy))
          if (lean < (kneels ? 44 : 46)) break
        }
      } else if (up && lean > 42 && down > 0.34) for (let u = 0.2; u <= 1.001; u += 0.2) {
        // At a table the knees only give way a little.
        legs = { hy: from - 0.17 * u, hz: me.fore - 0.07 * u, knee: 8 + 8 * u }
        lean = leanFor(far - legs.hz + me.fore, down - (from - legs.hy))
        if (lean < 44) break
      }
      // Getting up takes as long as the way is far.
      d = max(d, 0.55 + 1.05 * (legs ? from - legs.hy : 0))
      this.bends.push({ a, b, c, d, lean: min(lean, me.sits ? 46 : 70), legs, both: !kneels, front: kneels ? (knelt || side > 0 ? 'L' : 'R') : null, twist: turn, idle: !me.sits && !kneels && side && !this.busy(side > 0 ? 'L' : 'R', b) ? (side > 0 ? 'L' : 'R') : null })
      // How far it really goes is seen on the body itself: it bends on until the arm gets there.
      const B = this.bends[this.bends.length - 1]
      if (hand && !me.sits) for (let n = 0; n < 16; n++) {
        this.goHome()
        this.solve(b)
        const lack = w.distanceTo(this.frame.sh[hand]) / me.s - (UPPER + LOWER) * 0.985 - 0.03
        if (lack < 0.003) break
        // For what is far away the back bends a little more; only for what is low it bends far, and the knees with it.
        const most = y > 0.62 ? max(B.lean, 44) : 74
        if (B.lean < most) B.lean = min(most, B.lean + max(1.5, lack * 130))
        else if (legs && ledge === null && y < 0.5) legs.hy = max(0.3, legs.hy - lack)
        else break
      }
      if (!legs) return c
      // Nobody walks off from down there: the way goes on when they are nearly up.
      const free = c + d * 0.72
      for (const m of this.moves) if (m.to && m.at > b - 0.05 && m.at < free) { const late = free - m.at; (m.at = free), (m.dur = max(0.4, m.dur - late)) }
      this.moves.sort((p, q) => p.at - q.at)
      return free
    }
    /** The mouth moves with the words that are said. */
    talk(at = 0, dur = 99) {
      this.talks.push({ at, end: at + dur })
      return this
    }

    /** Back to where it was placed; whatever moves it is added again for this moment. */
    goHome() {
      this.home ??= { p: this.position.clone(), r: this.rotation.y }
      this.position.copy(this.home.p)
      this.rotation.y = this.home.r
    }
    /**
     * Lifts a barbell with both hands, once at every time in the list: 'overhead', 'deadlift', 'curl' or 'bench'.
     * 'squat' has it on the back and goes down and up again.
     */
    lift(bar, times = [], kind = 'overhead', o = {}) {
      const K = LIFTS[kind]
      if (!K) return this
      const list = [].concat(times).sort((a, b) => a - b)
      const u = new Track(0), soft = x => calm(x ** 0.86)
      const go = (v, at, dur) => (u.to(v, at, dur, soft), K.a !== K.b && this.pose(v ? K.b : K.a, at, dur, { headP: 0 }, soft))
      this.pose(K.a, -1, 0.001, { headP: 0 })
      list.forEach((t, k) => {
        const next = list[k + 1] ?? 1e9, up = min(0.66, (next - t) * 0.42), stay = K.back ? 0.06 : min(0.32, (next - t) * 0.17)
        go(1, t, up)
        if (next < 1e9 || o.down || K.back) go(0, t + up + stay, min(0.7, (next - t) * 0.4))
      })
      // The hands close around the bar.
      bar.updateWorldMatrix(true, true)
      this.updateWorldMatrix(true, false)
      const sP = this.getWorldScale(new T.Vector3()).x, sB = bar.getWorldScale(new T.Vector3()).x
      const said = (bar.userData.grip ??= bar.L?.position.x ?? 0.28), own = abs(said - 0.28) > 1e-4 ? (said * sB) / sP : K.grip
      const grip = min(own, (0.565 * sB) / sP - 0.05), x = (grip * sP) / sB, near = skinOf(bar, new T.Vector3(x * sB, 0, 0), 0.05)
      let r = 0
      for (let i = 0; i < near.length; i += 3) if (abs(near[i] - x * sB) < 0.03) r = max(r, hypot(near[i + 1], near[i + 2]) / sP)
      if (!(r > 0.004 && r < 0.05)) r = 0.0155 / sP
      if (bar.L) (bar.L.position.x = x), (bar.R.position.x = -x)
      bar.userData.airy = true
      this.bar = {
        g: bar, u, K, kind, grip, ...fistOn(r), w: this.o.build ?? 1, fat: this.fit, r,
        low: (boxOf(bar, true).max.y * sB + 0.008) / sP, long: (UPPER + LOWER) * 0.986 + HOOK, wide: grip - 0.153 * (this.o.build ?? 1),
      }
      return this
    }
    /** The numbers of the body and the place of the bar at a moment of the lift. */
    underBar(S, t, walk) {
      const M = this.bar, v = M.u.get(t), { w, fat, r } = M
      let y, z, hint
      const hang = (sh, z, up = -1) => sh.y + up * sqrt(max(0.01, M.long ** 2 - M.wide ** 2 - (z - sh.z) ** 2))
      if (M.kind === 'deadlift') {
        // First the legs push, then the back comes up. The bar goes up along the legs.
        const D = (M.start ??= overBar(M)), high = 1.336 - sqrt(M.long ** 2 - M.wide ** 2 - 0.0144)
        Object.assign(S, straight(lerp(D.a, -2, v ** (2.5 - 7.6 * clamp(M.low - 0.198, 0, 0.14))), { fBx: 0.1, oB: 9, knee: 5 }), { hy: 0, hz: 0 })
        const o = shoulderAt(S), dz = lerp(0.02, -0.12, v)
        y = lerp(M.low, high, v)
        z = lerp(D.z, 0.115 * M.w + r, v)
        S.hy = y + sqrt(M.long ** 2 - M.wide ** 2 - dz * dz) - o.y
        S.hz = z + dz - o.z
        // Along the legs, whatever the knees do.
        const on = frontAt(S, y, M) + r + 0.001, free = z - on
        z = on + 0.2 * (free + hypot(free, 0.012))
        hint = () => new T.Vector3(0.5, 0, -1)
      } else if (M.kind === 'curl') {
        // The elbows stay at the ribs, the forearms go up.
        const e = lerp(1, 13, v) * DEG, h = M.hook, form = v => ({ ...straight(lerp(-1, -4, v), { fBx: 0.12, oB: 10, knee: 8 }), hy: 0.912, hz: 0.005 })
        const at = (S, e, q) => { const sh = shoulderAt(S), c = cos(q * DEG), s = sin(q * DEG); return { y: sh.y - 0.283 * cos(e) - 0.25 * c - h.y * c + h.z * s, z: sh.z + 0.283 * sin(e) + 0.25 * s + h.y * s + h.z * c } }
        // It starts as low as it can in front of the thighs.
        for (const F = form(0); !(M.from > 0) || (M.from < 40 && at(F, DEG, M.from).z < frontAt(F, at(F, DEG, M.from).y, M) + r + 0.006); ) M.from = (M.from ?? 3.5) + 0.5
        Object.assign(S, form(v))
        ;({ y, z } = at(S, e, lerp(M.from, 132, v)))
        hint = () => new T.Vector3(0.05, -0.28 * cos(e), 0.28 * sin(e))
      } else if (M.kind === 'squat') {
        // The bar lies on the back below the neck and stays over the feet.
        Object.assign(S, straight(lerp(11, 47, v), { fBx: 0.17, oB: 22, knee: 24 }), { hy: lerp(0.9, 0.5, v), hz: 0 })
        const on = q => backAt(q, 0.79, -(0.109 * w * lerp(fat, 1, 0.3) + r - 0.004))
        S.hz = lerp(0.0, 0.05, v) - on(S).z
        ;({ y, z } = on(S))
      } else if (M.kind === 'bench') {
        // From the breast to over the shoulders.
        Object.assign(S, straight(0), { hy: 0.918, hz: 0 })
        const sh = shoulderAt(S), low = backAt(S, 0.56, 0.121 * w * fat * 1.01 + 0.009 + r)
        y = lerp(low.y, sh.y - 0.01, v * v * (3 - 2 * v))
        z = lerp(low.z, sh.z + sqrt(M.long ** 2 - M.wide ** 2), v)
      } else {
        // From the collarbones around the face to over the head.
        Object.assign(S, straight(lerp(-5, -1, v), { fBx: 0.14, oB: 14, knee: 10 }), { hy: 0.908, hz: lerp(0.012, 0, v), shrug: 0.03 * smooth(0.5, 1, v) })
        const sh = shoulderAt(S), low = backAt(S, 0.87, 0.098 * w + r + 0.004), head = backAt(S, 1, 0.018, 0.136)
        y = lerp(low.y, hang(sh, 0.02, 1), v)
        const line = lerp(low.z, 0.02, smooth(0.3, 1, v)), size = (this.o.headSize ?? 1.18) / 1.18
        z = lerp(line, head.z + (0.158 + (this.o.cap || this.o.hair === 'cap' ? 0.05 : this.o.hair === 'curly' ? 0.012 : 0)) * size + r, exp(-(((y - head.y) / (0.175 * size)) ** 2)))
      }
      // Room for the knees of somebody who walks with it.
      if (y < 0.95) (z += 0.07 * walk), (y += 0.015 * walk)
      // The neck takes back most of what the back leans.
      S.headP -= (S.tilt + S.lean) * 0.71
      const down = S.lay ? new T.Vector3(0, 0, -LOWER) : new T.Vector3(0, -LOWER, 0)
      // Pushing: the elbows are under the bar.
      hint ??= (S0, W, s) => W.clone().add(down).sub(S0).multiply(new T.Vector3(s, 1, 1)).add(S.lay ? new T.Vector3(0.08 + 3 * max(0, S.slip.side - 0.16 * w), -0.16, 0) : new T.Vector3(0.07, 0, 0.09))
      S.bar = { M, y, z, hint }
    }
    putBar({ M, y, z }) {
      const g = M.g, q = this.getWorldQuaternion(new T.Quaternion()), p = this.body.localToWorld(new T.Vector3(0, y, z))
      if (g.parent) (g.parent.updateWorldMatrix(true, false), g.parent.worldToLocal(p), q.premultiply(g.parent.getWorldQuaternion(new T.Quaternion()).invert()))
      g.position.copy(p)
      g.quaternion.copy(q)
      g.updateMatrixWorld(true)
    }
    /** A hand on the bar: it turns around it until it goes on where the forearm points. */
    gripBar({ M, y: by, z: bz, hint }, k, S0, W0) {
      const s = k === 'L' ? 1 : -1, h = M.hook, X = new T.Vector3(M.K.under ? s : -s, 0, 0)
      const c = new T.Vector3(s * M.grip, by, bz), d = c.clone().sub(S0).normalize(), y = new T.Vector3(), z = new T.Vector3(), from = S0.clone()
      let E
      for (let n = 0; n < 14; n++) {
        y.copy(d).addScaledVector(X, -d.dot(X)).normalize()
        z.copy(k === 'L' ? y.clone().cross(X) : X.clone().cross(y))
        const b = M.K.bent * DEG, y0 = y.clone()
        y.multiplyScalar(cos(b)).addScaledVector(z, -sin(b))
        z.multiplyScalar(cos(b)).addScaledVector(y0, sin(b))
        W0.copy(c).addScaledVector(y, -h.y).addScaledVector(z, -h.z)
        // What the arms are short of comes from the shoulders.
        S0.copy(from).addScaledVector(W0.clone().sub(from).normalize(), clamp(W0.distanceTo(from) - (UPPER + LOWER) * 0.99, 0, 0.05))
        E = bend(S0, W0, UPPER, LOWER, hint(S0, W0, s).multiply(new T.Vector3(s, 1, 1)))
        d.lerp(W0.clone().sub(E).normalize(), 0.6).normalize()
      }
      return [E, quat(y.clone().cross(z), y, z), M.closed]
    }
    /** Finds the bench under somebody who lies down to press: the whole back and the head on it, the feet on the floor. */
    onPad(S) {
      const P = (this.padded ??= this.findPad()), x = S.pad
      S.slip = { y: P.y * x, z: P.z * x, out: P.out * x, side: P.side }
      S.headP += P.head * x
      for (const k of ['L', 'R']) (S[`f${k}x`] = lerp(S[`f${k}x`], P.fx, x)), (S[`f${k}y`] = lerp(S[`f${k}y`], P.fy, x)), (S[`f${k}z`] = lerp(S[`f${k}z`], P.fz, x)), (S[`g${k}`] = lerp(S[`g${k}`], 90, x)), (S[`o${k}`] *= 1 - x)
      S.knee = lerp(S.knee, P.knee, x)
    }
    findPad() {
      const w = this.o.build ?? 1, hy = POSES.bench.hy, lies = this.num.pad.keys.find(k => k.v > 0 && k.at > 0), m = this.spotAt(this.num.pad.v0 > 0 || !lies ? 0 : lies.at + lies.dur).m, s = new T.Vector3().setFromMatrixScale(m).y
      const zero = new T.Vector3().applyMatrix4(m), but = this.bar?.g ?? null
      const top = (x, z, a = 0.5, b = -0.15) => { const v = new T.Vector3(x, 0, z).applyMatrix4(m), y = this.st.topAt(v.x, v.z, zero.y + a * s, zero.y + b * s, but); return y === null ? null : (y - zero.y) / s }
      const on = top(0, 0), y = on ?? top(0, 0, -0.1, -3) ?? -zero.y / s, ends = (dx, dz) => { let k = 0; while (k < 200 && top(dx * k * 0.01, dz * k * 0.01, y + 0.03, y - 0.03) !== null) k++; return k * 0.01 }
      const pad = on !== null && { side: ends(1, 0) + 0.01, feet: ends(0, 1), head: ends(0, -1) }
      // The back touches it, and the head has room at the end.
      const back = 0.121 * w * this.fit - 0.007, z = pad ? clamp(0, min(0.9 - pad.head, pad.feet - 0.13), pad.feet - 0.13) : 0
      const out = { y: y + back - 0.006 - 0.13, z, out: 0, side: pad ? pad.side : 0.16, head: clamp(-3 - 510 * (back - 0.114) + 550 * (min(0.135, -boxOf(this.head).min.z * this.head.scale.x) - 0.1225), -22, 10) }, lie = y + back - 0.006
      const put = (fx, py, pz, knee) => ({ ...out, fx, fy: hy + z - pz, fz: py - lie, knee })
      // Feet beside the bench, where the legs come around it best.
      let best = null
      const deep = v => {
        if (!pad) return 0
        // How far from the pad, whose edges are round.
        const q = 0.035, dx = abs(v.x) - pad.side + q, dy = v.y - y + q, dz = v.z - pad.feet + q
        return hypot(max(0, dx), max(0, dy), max(0, dz)) + min(0, max(dx, dy, dz)) - q
      }
      if (pad) for (let fx = 0.16; fx < 0.42; fx += 0.02) for (let dz = 0.02; dz < 0.5; dz += 0.03) {
        const at = (a, b) => top(a, z + dz + b, y - 0.1, -3) ?? -zero.y / s
        const low = at(fx, 0), clear = [[-0.05, -0.08], [0.05, -0.08], [-0.05, 0.05], [0.05, 0.05], [-0.05, 0.19], [0.05, 0.19]].every(([a, b]) => abs(at(fx + a, b) - low) < 0.012)
        if (!clear) continue
        for (const knee of [0, 12, 24, 36, 48]) {
          const Q = put(fx, low + 0.088, z + dz, knee), A = new T.Vector3(0.082 * w, hy - 0.055, 0), C = new T.Vector3(Q.fx, Q.fy, Q.fz)
          const far = A.distanceTo(C)
          if (far > 0.765) continue
          const K = bend(A, C, 0.4, 0.385, new T.Vector3(sin(knee * DEG), 0.12, cos(knee * DEG)))
          const real = v => new T.Vector3(v.x, v.z + lie, hy + z - v.y), a = real(A), b = real(K), c = real(C)
          let sunk = 0
          for (let u = 0.1; u <= 1; u += 0.075) sunk = max(sunk, lerp(0.088 * w, 0.068, u) - deep(a.clone().lerp(b, u)), lerp(0.066, 0.055, u) - deep(b.clone().lerp(c, u)))
          const cost = 60 * max(0, sunk - 0.004) + 2.4 * max(0, fx - 0.2) + 1.6 * abs(b.z - c.z) + 1.2 * abs(b.x - c.x) + 3 * max(0, far - 0.7)
          if (!best || cost < best.cost) best = { ...Q, cost, sunk, out: clamp(atan2(b.x - a.x, max(0.05, b.z - a.z)) / DEG * 0.6, 0, 26) }
        }
      }
      // Too short for that, or no bench at all: the feet stand where the back lies.
      return best && best.sunk < 0.014 ? best : put(0.1, y + 0.088, z + 0.33, 4)
    }

    /** What is under, behind and in front of somebody who sits at a spot, in their own measure. null when there is no seat. */
    seatAt(me, lies = 0) {
      const top = (x, z, hi, lo) => {
        const v = new T.Vector3(x, 0, z).applyMatrix4(me.m), y = this.st.topNear(v.x, v.z, me.at.y + hi, me.at.y + lo)
        return y === null ? null : (y - me.at.y) / me.s
      }
      const found = []
      for (const x of [-0.09, 0.09]) for (const z of [-0.12, 0, 0.1]) { const y = top(x, z, 0.82, 0.2); if (y !== null) found.push(y) }
      if (found.length < 3) return null
      const y = found.sort((a, b) => a - b)[floor(found.length / 2)]
      // The front edge of the seat. What is higher is a table, and what is lower is a frame the shins have to clear.
      const under = (z, hi, lo) => { const h = [-0.09, 0.09].map(x => top(x, z, hi, lo)).filter(q => q !== null); return h.length ? max(...h) : null }
      let edge = 0.1, front = null, table = null
      for (let z = 0.1; z < 0.8; z += 0.02) { const h = under(z, 0.95, 0.02); if (h === null || abs(h - y) > 0.09) break; edge = z }
      for (let z = edge; z < edge + 0.3; z += 0.02) { if (under(z, (y + 0.05) * me.s, 0.06) === null) break; front = z }
      for (let z = 0; z < 0.8; z += 0.02) if ([-0.12, 0.12].some(x => top(x, z, (y + 0.6) * me.s, (y + 0.12) * me.s) !== null)) { table = z; break }
      let slide = clamp(edge - 0.235, 0, 0.4)
      // A seat that is high for these legs: they sit further to the front, the thighs slope down and the feet reach the floor.
      const high = y - 0.41
      let drop = 0, step = 0, stepZ = 0
      if (high > 0.012 && high < 0.17) (drop = high), (slide = lerp(slide, max(slide, edge), clamp(drop / 0.09) * (1 - 0.7 * lies)))
      else if (high >= 0.17) for (let z = 0.06; z < 0.5 && !step; z += 0.006) { const h = top(0, z, (y - 0.24) * me.s, 0.12); if (h !== null && top(0, z, (y - 0.09) * me.s, (h + 0.04) * me.s) === null) (step = h), (stepZ = z + 0.03) }
      // A foot rest has air above it. What is solid up to the seat is the seat itself.
      if (table !== null) slide = min(slide, max(0, table - 0.075))
      // And always in front of the backrest. Whoever slumps leans on it, however far back it is.
      let rest = null
      for (let z = 0; z > -0.45; z -= 0.012) if ([-0.12, 0, 0.12].some(x => top(x, z, 1.3, (y + 0.12) * me.s) !== null)) { slide = max(slide, z + 0.245); rest = z; break }
      // Hands go on the table when it is close.
      const desk = table !== null && !lies && table - slide < 0.34 ? top(0, table + 0.05, (y + 0.6) * me.s, (y + 0.12) * me.s) ?? 0 : 0
      return { y, spot: new T.Vector3(0, y, 0).applyMatrix4(me.m), edge, front: front ?? edge, table, slide, drop, rest, step, stepZ, desk, deskZ: desk ? table : 0 }
    }
    /**
     * Goes through everything they do in order and finds the seat under them: the hips go on it, whatever it is and however
     * tall they are. Getting up and sitting down happen on feet that stay where they are, in front of the seat.
     */
    findSeats() {
      if (this.parent?.rise) return
      const N = this.num, both_ = (k, t) => (N[`fL${k}`].get(t) + N[`fR${k}`].get(t)) / 2
      // Nobody walks off while they still sit.
      for (const m of this.moves.filter(m => m.to)) {
        const u = this.ups.filter(q => q.at <= m.at + 0.05).sort((a, b) => a.at - b.at).pop()
        if (!u?.sit) continue
        this.pose('stand', m.at, 0.8)
        const late = min(0.62, m.dur * 0.5)
        ;(m.at += late), (m.dur -= late)
      }
      const calmly = (u, least) => {
        if (u.dur >= least || u.at < 0) return
        for (const k in N) for (const q of N[k].keys) if (q.at === u.at && q.dur < least && q.dur > 0.01) q.dur = least
        u.dur = least
      }
      {
        // Up from a seat or a knee takes its time, and a walk waits until they are nearly up.
        const log = [...this.ups].sort((a, b) => a.at - b.at)
        log.forEach((u, i) => {
          const before = log[i - 1]
          if (!before || u.lies || LOW.has(before.name) === LOW.has(u.name)) return
          const ground = u.name === 'floor' || before.name === 'floor'
          calmly(u, ground ? 1.15 : 0.62)
          if (ground && u.at > 0) this.getups.push({ a: u.at - 0.05, b: u.at + u.dur * 0.45, c: u.at + u.dur * 0.58, d: u.dur * 0.5, k: 1.5 })
          if (!LOW.has(u.name)) for (const m of this.moves) if (m.to && m.at >= u.at - 0.05 && m.at < u.at + u.dur * 0.72) { const late = u.at + u.dur * 0.72 - m.at; (m.at += late), (m.dur = max(0.4, m.dur - late)) }
        })
      }
      const shift = (by, u) => { this.moves.push({ shift: by, at: u.at, dur: u.dur, e: ease(u.e) }); this.moves.sort((a, b) => a.at - b.at) }
      let was = 0, seat = null, up = null, again = null
      // With a table in front nobody stands up into it: they stand right behind its edge, the feet come back in two small
      // steps, and a chair is pushed back for that and drawn in again.
      const tight = (far, u, me, sits) => {
        if (!seat || seat.table === null) return far
        const room = max(0.02, seat.table - 0.17), by = far - room, back = seat.edge + 0.1 - room
        again = null
        if (by < 0.03) return far
        this.steps.push({ at: u.at, dur: u.dur, by: sits ? -by : by, e: ease(u.e) })
        // Sitting down again at the same place is the same way back.
        again = v => { this.steps.push({ at: v.at, dur: v.dur, by: -by, e: ease(v.e) }); if (this.pulled?.pulls && back > 0) this.pulled.pulls.push({ at: v.at, dur: v.dur, by: -back * me.s, e: ease(v.e) }) }
        const chair = this.st.whatAt(seat.spot.x, seat.spot.z, seat.spot.y)
        if (chair && !this.st.tracks.has(chair) && !this.st.goods.has(chair)) {
          const b = new T.Box3().setFromObject(chair).getSize(new T.Vector3())
          if (max(b.x, b.z) < 0.9 && back > 0) {
            if (!chair.pulls) {
              const home = chair.position.clone(), way = me.ahead.clone()
              chair.pulls = []
              this.st.tick(t => chair.position.copy(home).addScaledVector(way, -chair.pulls.reduce((d, m) => d + m.by * m.e(clamp((t - m.at) / m.dur)), 0)))
              if (sits) chair.pulls.push({ at: -9, dur: 0.01, by: back * me.s, e: x => x })
            }
            chair.pulls.push({ at: u.at, dur: u.dur, by: (sits ? -back : back) * me.s, e: ease(u.e) })
            this.pulled = chair
          }
        }
        return room
      }
      for (const u of [...this.ups].sort((a, b) => a.at - b.at)) {
        const first = u.at < 0, end = u.at + u.dur
        if (!u.sit) {
          if (was && seat && !u.lies) {
            const me = this.spotAt(u.at), far = tight(both_('z', u.at) - both_('z', end + 0.01) + N.slide.get(u.at) + N.toes.get(u.at), u, me, false)
            shift((up = { at: u.at, far: far * this.spotAt(u.at).s }).far, u)
            this.makeRoom(u)
            this.getups.push({ a: u.at - 0.14, b: u.at + u.dur * 0.42, c: u.at + u.dur * 0.46, d: u.dur * 0.62 })
          }
          was = 0
          if (u.lies) seat = up = null
          continue
        }
        const walked = this.moves.filter(m => m.to && m.at <= u.at).pop()
        const back = !was && up && !(walked && walked.at >= up.at)
        if (back) shift(-up.far, u), again?.(u)
        const tilt = N.tilt.get(end + 0.01)
        if (!was && !u.lies && !back) this.faceOut(u, walked, first)
        const me = this.spotAt(end + 0.4), found = this.seatAt(me, tilt < -12 ? 1 : 0)
        if (!found) (this.nowhere ??= []).push(u.at)
        seat = found
        const q = found ?? { y: 0.42, slide: 0, drop: 0, rest: 0, step: 0, stepZ: 0, front: 0.1, desk: 0, deskZ: 0 }
        const fz = both_('z', end + 0.01)
        if (q.desk) {
          const inv = me.m.clone().invert(), things = []
          for (const { g } of this.st.small) if (g.parent === this.st.scene) things.push([g.position.clone(), g])
          for (const g of this.st.goods.values()) for (const z of g.steps) if (z.place) things.push([z.place, g.g])
          const near = things.map(([v, g]) => { const b = boxOf(g), z = b.getSize(new T.Vector3()); return [v.clone().applyMatrix4(inv), (min(z.x, z.z) / 2) * g.scale.x / me.s] }).filter(([v]) => v.y > q.desk - 0.05 && v.y < q.desk + 0.1 && v.length() < 1.6)
          this.deskOff = {}
          for (const [k, s] of [['L', 1], ['R', -1]]) {
            const room = ([dx, dz]) => { const x = s * (0.105 + dx), z = q.deskZ + 0.125 + dz; return min(9, ...near.map(([v, r]) => min(...[-0.05, 0.02, 0.1].map(u => hypot(v.x - (x - s * 0.48 * u), v.z - (z + 0.87 * u)))) - r - 0.045)) }
            this.deskOff[k] = [[0, 0], [0.05, 0], [0.1, 0], [0.05, -0.05], [0.12, -0.05], [0.17, 0], [0.18, -0.07], [-0.02, -0.08]].sort((a, b) => (room(b) > 0) - (room(a) > 0))[0]
          }
        }
        const toes = q.step ? 0 : clamp(q.front + 0.115 - fz - q.slide, 0, 0.24), gap = q.rest === null ? 0 : max(0, q.slide - 0.15 - q.rest)
        const now = { seat: q.y, desk: q.desk, deskZ: q.deskZ, slide: q.slide, drop: q.drop, toes, step: q.step, stepZ: q.stepZ, fwd: q.rest === null ? 1 : 0, back: tilt < -8 && gap > 0.05 ? clamp(Math.atan2(gap, 0.42) / DEG + tilt * 0.5, 0, 16) : 0 }
        // Somebody who only now sits down has no seat before; somebody who moves on it does so slowly.
        for (const k in now) first ? (N[k].v0 = now[k]) : N[k].to(now[k], u.at, was ? u.dur : 0.001, u.e)
        if (!was && !first && found && !back && !u.lies) {
          // They come to a stand in front of the seat, not in it.
          const far = tight(fz + q.slide + toes, u, me, true) * me.s
          if (walked) {
            const start = this.spotAt(walked.at).at
            walked.to = walked.to.clone().addScaledVector(me.ahead, far)
            // Around the bench, not through it.
            const way = this.route(start, walked.to, start.y, u.at)
            if (way?.length > 1) {
              const a = hypot(way[0].x - start.x, way[0].z - start.z), b = hypot(walked.to.x - way[0].x, walked.to.z - way[0].z), d = (walked.dur * a) / (a + b)
              this.moves.push({ to: way[0], at: walked.at, dur: d, run: walked.run, flow: 1 })
              ;(walked.at += d), (walked.dur -= d), (walked.flow = 2)
              this.moves.sort((p, q) => p.at - q.at)
            }
          }
          else this.home.p.addScaledVector(this.parent ? me.ahead.clone().applyQuaternion(this.parent.getWorldQuaternion(new T.Quaternion()).invert()) : me.ahead, far)
          shift(-far, u)
        }
        if (!was && !first && found && !u.lies) this.getups.push({ a: u.at - 0.04, b: u.at + u.dur * 0.46, c: u.at + u.dur * 0.6, d: u.dur * 0.62 })
        was = 1
      }
    }
    /** Who sits down looks to the front of the seat. On a log or a low bench they turn round, away from it. */
    faceOut(u, walked, first) {
      const end = u.at + u.dur, me = this.spotAt(end + 0.4), found = this.seatAt(me, 0)
      if (!found || this.parent !== this.st.scene) return
      const thing = this.st.whatAt(found.spot.x, found.spot.z, found.spot.y), since = walked ? walked.at + walked.dur - 0.05 : -1
      let r = null
      if (thing?.userData.front) r = heading(flatten(new T.Vector3(0, 0, 1).applyQuaternion(thing.getWorldQuaternion(new T.Quaternion()))))
      else if (!first && walked && walked.turn === undefined && !found.desk && found.y < 0.62 && !this.moves.some(m => m.turnOnly !== undefined && m.at > since)) r = me.r + PI
      if (r === null || abs(turnTo(0, r - me.r, 1)) < (walked ? 0.02 : 0.85)) return
      if (first) {
        this.st.mended.push(`the person in ${this.o.top ?? 'accent'} sat the wrong way round on their seat; they look to its front now. Give a person the same "turn" as the seat.`)
        this.home.r = r
        this.position.copy(this.home.p)
        this.rotation.y = r
        return
      }
      this.moves = this.moves.filter(m => m.turnOnly === undefined || m.at < since || m.at > end)
      if (walked) (walked.turn = r / DEG), (walked.late = true), (walked.back = false)
      else this.turn(r / DEG, max(0, u.at - 0.55), 0.55)
    }
    /** Somebody gets up: whoever stands right in front of them takes a step back. */
    makeRoom(u) {
      const end = u.at + u.dur, me = this.spotAt(end + 0.02)
      for (const q of this.st.people) {
        if (q === this || q.parent !== this.st.scene) continue
        const z = q.spotAt(end), far = hypot(z.at.x - me.at.x, z.at.z - me.at.z), room = 0.86 * (me.s + z.s) / 2
        if (far > room - 0.06 || z.sits || q.num.lay.get(end) || abs(z.at.y - me.at.y) > 0.3 || q.moves.some(m => m.to && m.at > u.at - 0.3 && m.at < end)) continue
        const d = far > 0.05 ? flatten(z.at.clone().sub(me.at)) : me.ahead.clone()
        for (const a of [0, 0.5, -0.5, 1, -1]) {
          const to = me.at.clone().addScaledVector(d.clone().applyAxisAngle(Y, a), room).setY(z.at.y)
          if (!q.free(to, to.y)) continue
          const from = max(0, u.at - 0.12)
          q.moves.push({ to, at: from, dur: max(0.45, u.dur * 0.75), back: z.ahead.dot(d) < 0, turn: z.r / DEG })
          q.moves.sort((a, b) => a.at - b.at)
          break
        }
      }
    }
    /** Stands still for a moment, so that the cloth can be laid on. */
    dressUp() {
      const g = this.st.global0
      this.st.global0 = 0
      this.layout({ ...BASE, aLx: 0.16, aRx: 0.16 }, 0, 0, 0, 0)
      this.finish()
      this.skin.settle()
      this.st.global0 = g
    }
    /** Where the walks have brought this person at a moment. */
    where(t, p0, r0) {
      const p = p0.clone()
      let r = r0
      let walk = 0, phase = 0, run = 0, stride = 0, spin = null, carry = 0
      for (const m of this.moves) {
        if (t < m.at) break
        const x = clamp((t - m.at) / m.dur)
        if (m.lies) { r = this.lieMove(m.lies, x, p, r); continue }
        if (m.turnOnly !== undefined) {
          const a = turnTo(0, m.turnOnly * DEG - r, 1), r1 = r
          r = r1 + a * smooth(0, 1, x)
          spin = x < 1 && abs(a) > 0.5 ? { a, x, n: Math.ceil(abs(a) / 1.15), done: smooth(0, 1, x), soon: smooth(0, 1, min(1, x + 0.12 / m.dur)) } : null
          continue
        }
        if (m.shift !== undefined) {
          const go = m.e ? m.e(x) : smooth(0, 1, x)
          p.x += sin(r) * m.shift * go
          p.z += cos(r) * m.shift * go
          continue
        }
        const from = p.clone()
        const d = m.to.clone().sub(from)
        const far = hypot(d.x, d.z)
        const ramp = min(0.35, 0.3 / max(0.3, m.dur)), r0_ = m.flow === 2 ? 1e-4 : ramp, r1_ = m.flow === 1 ? 1e-4 : ramp, V = 1 / (1 - (r0_ + r1_) / 2)
        // Even speed with a soft start and stop.
        const go = x < r0_ ? (x * x * V) / (2 * r0_) : x > 1 - r1_ ? 1 - ((1 - x) ** 2 * V) / (2 * r1_) : (x - r0_ / 2) * V
        p.addScaledVector(d, clamp(go))
        const dirTo = m.turn !== undefined ? m.turn * DEG : atan2(d.x, d.z) + (m.back ? PI : 0)
        if (m.late && far > 0.3) r = turnTo(turnTo(r, atan2(d.x, d.z), smooth(0, min(1, 0.35 / m.dur), x)), dirTo, smooth(max(0, 1 - 0.5 / m.dur), 1, x))
        else r = turnTo(r, far > 0.05 ? dirTo : r, smooth(0, min(1, 0.35 / m.dur), x))
        const step = (m.run ? 2.3 : 1.36) * this.scale.y
        const cycles = max(0.5, Math.round((far / step) * 2) / 2)
        if (x < 1) {
          phase = (m.flow === 2 ? carry : 0) + clamp(go) * cycles * (m.back ? -1 : 1)
          walk = (m.flow === 2 ? 1 : smooth(0, ramp * 0.8, x)) * (m.flow === 1 ? 1 : smooth(1, 1 - ramp * 0.8, x))
          run = m.run ? 1 : 0
          stride = far / cycles / this.scale.y
        } else carry = cycles
      }
      return { p, r, walk, phase, run, stride, spin }
    }
    solve(t) {
      const S = {}
      for (const k in this.num) S[k] = this.num[k].get(t)
      const { p, r, walk, phase, run, stride, spin } = this.where(t, this.position, this.rotation.y)
      if (stride) this.stride = stride
      // Whoever walks is on their feet.
      const up = 1 - smooth(0, 0.6, walk)
      if (S.hy < 0.8) for (const k of ['hy', 'hz', 'tilt', 'lean', 'hunch', 'fLy', 'fRy', 'gL', 'gR']) S[k] = lerp(BASE[k], S[k], up)
      for (const k of ['sit', 'rL', 'rR']) S[k] *= up
      if (S.sit > 0) {
        // Without anything to lean on nobody leans back: they sag forward, or only the head goes back.
        const sag = S.fwd * S.sit * smooth(-6, -12, S.tilt)
        if (sag > 0) (S.lean = lerp(S.lean, S.headP < 0 ? 0 : 20, sag)), (S.rAt = lerp(S.rAt, 0.3, sag)), (S.headP = lerp(S.headP, S.headP * 0.7, sag)), (S.tilt = lerp(S.tilt, 0, sag))
        S.hy = lerp(S.hy, S.seat + 0.132 + S.drop * 0.12, S.sit)
        S.hz += S.slide * S.sit
        for (const k of ['fLz', 'fRz']) S[k] += (S.slide + S.toes) * S.sit
        S.tilt -= S.back * S.sit
        S.headP += S.back * S.sit * 0.7
      }
      for (const b of this.steps) if (t > b.at - 0.01 && t < b.at + b.dur + 0.01) {
        // The body moves by the whole way; each foot stays where it is and follows with a step.
        const x = clamp((t - b.at) / b.dur), go = b.e(x)
        for (const [k, off] of [['R', 0.08], ['L', 0.46]]) { const u = clamp((x - off) / 0.46); (S[`f${k}z`] += b.by * (go - smooth(0, 1, u))), (S[`f${k}y`] += 0.05 * sin(u * PI)) }
      }
      // Getting up: first the chest comes over the feet, then the legs push. Sitting down is the same the other way round.
      let heave = 0
      for (const b of this.getups) heave = max(heave, (b.k ?? 1) * smooth(b.a, b.b, t) * (1 - smooth(b.c, b.c + b.d, t)))
      if (heave > 0) (S.lean += 30 * heave), (S.headP -= 17 * heave)
      // Bending for something that has to be reached. Several at once do not add up.
      let lean = 0, twist = 0
      for (const b of this.bends) {
        const x = span(b.a, b.b, t) * (1 - span(b.c, b.c + b.d, t))
        if (x <= 0) continue
        lean = max(lean, b.lean * x)
        if (b.idle) S[`r${b.idle}`] = max(S[`r${b.idle}`], smooth(0, 1, x) * smooth(18, 34, b.lean))
        if (abs(b.twist * x) > abs(twist)) twist = b.twist * x
        if (b.legs) {
          // The knee goes down first and the back follows.
          const go = b.both ? x : span(b.a, b.b - (b.b - b.a) * 0.15, t) * (1 - span(b.c + b.d * 0.15, b.c + b.d, t))
          for (const k in b.legs) S[k] = lerp(S[k], b.legs[k], go)
          // The free hand rests on the knee in front.
          if (b.front) S[`r${b.front}`] = max(S[`r${b.front}`], go)
          S.rAt = lerp(S.rAt, 0.3, go)
        }
      }
      if (!S.lay) S.twist += this.lookTurn(t, p, r) * (S.sit > 0.5 ? 0.34 : 0.26) * up
      if (!S.lay) {
        S.lean += lean
        S.headP -= lean * 0.25
        S.hz -= sin(lean * DEG) * 0.05
        S.twist += twist
      }
      this.position.copy(p)
      this.rotation.y = r
      this.updateMatrixWorld()
      this.layout(S, t, walk, phase, run, S.hy > 0.8 && !S.lay && walk < 0.05 ? spin : null)
    }

    // ------------------------------------------------ lying down and getting up
    /** From the feet to the ground or into bed, or back: the numbers change half way, and lieNow draws the way there. */
    lieDown(want, at, dur, face, e) {
      at = max(at, ...this.lies.map(l => l.at + l.dur))
      const was = this.last, low = o => !o.lay && !o.sit && o.hy < 0.3
      const l = { at, up: !want.lay, sits: !!(want.lay ? was : want).sit, low: low(want.lay ? was : want) }
      const now = this.where(at, this.position, this.rotation.y), bed = this.liePlan(l, now).bed
      if (!l.up && l.sits && !bed) {
        // From a chair: up first, and away from it.
        const to = now.p.clone().addScaledVector(new T.Vector3(0, 0, 1).applyAxisAngle(Y, now.r), 0.5 + this.scale.y)
        this.pose('stand', at, 0.7).walk([to.x, to.y, to.z], at + 0.5, 1.1)
        return this.lieDown(want, at + 1.6, dur, face, e)
      }
      l.dur = max(dur, bed ? (l.up ? (l.sits ? 1.8 : 2.4) : 2.8) : l.low ? 1.6 : 2)
      const mid = at + l.dur / 2, end = at + l.dur
      this.lies.push(l)
      this.moves.push({ lies: l, at, dur: l.dur })
      this.moves.sort((a, b) => a.at - b.at)
      this.ups.push(want.sit ? { at: mid, dur: l.dur / 2, sit: want.sit, name: 'sit', lies: true, e } : { at, dur: l.dur, sit: 0, name: want.lay ? 'lie' : 'stand', lies: true, e })
      for (const [k, v] of Object.entries(want)) {
        if (!(k in this.num)) continue
        if (face.includes(k)) this.num[k].to(v, l.up ? at : at + l.dur * 0.7, l.dur * 0.3, e) // eyes open first and close last
        // A trace of lying tells everybody that they do not stand yet.
        else if (k === 'lay') this.num.lay.to(l.up ? -1e-3 : v, mid, 0.001).to(l.up ? 0 : -1e-3, l.up ? end : at, 0.001)
        else this.num[k].to(v, mid, 0.001)
        this.last[k] = v
      }
      return this
    }
    /** Nobody walks before they are on their feet. */
    onFeet(at, dur) {
      if (this.num.lay.get(at) < -1) this.pose('stand', at, 1)
      const free = max(at, ...this.lies.filter(l => l.up && l.at <= at).map(l => l.at + l.dur - 0.12))
      return [free, free > at ? max(dur * 0.7, at + dur - free) : dur]
    }
    /** Where this happens: O is where the hips lie, r which way the feet point. In a bed also the side they get out of. */
    liePlan(l, { p, r }) {
      // On the edge the hips are so far in, and the feet so far in front of them.
      const s = this.scale.y, inset = min(0.2, 0.235 * s), step = min(inset + 0.16, max(0.36 * s, inset + 0.07))
      if (!l.low && this.parent === this.st.scene) for (const bed of this.st.beds ?? []) {
        const { w, l: long, top, pillows } = bed.bed, B = bed.position, turn = bed.rotation.y, v = p.clone().sub(B).applyAxisAngle(Y, -turn)
        const place = (x, z) => new T.Vector3(x, top, z).applyAxisAngle(Y, turn).add(B)
        const z = -long / 2 + 0.31 + 0.7 * s
        if (l.up) {
          const c = cos(r - turn)
          if (abs(v.x) > w / 2 || abs(v.z) > long / 2 || abs(v.y - top) > 0.15 || abs(c) < 0.8) continue
          // Out on the nearer side, from the middle on the one that is seen, unless there is no room to stand.
          const open = [1, -1].filter(q => !this.st.settled || this.free(place(q * (w / 2 + 0.3), v.z).setY(B.y), B.y)), near = v.x - 0.2 * sin(turn) + 0.05 * cos(turn), q = (open.length ? open : [1, -1]).sort((a, b) => b * near - a * near)[0]
          return { bed, O: place(v.x, pillows && c > 0 ? z : v.z), r, side: q * Math.sign(c), far: w / 2 - q * v.x, floor: B.y, top: top + B.y, inset, step }
        }
        const out = abs(v.x) - w / 2
        if (abs(v.y) > 0.1 || out < (l.sits ? -0.35 : -0.05) || out > 0.75 || abs(v.z) > long / 2 + 0.1) continue
        const q = Math.sign(v.x), full = this.st.people.some(o => o !== this && o.inBed(bed, l.at)), x = q * max(0, w / 2 - (full ? 0.36 : 0.6))
        return { bed, O: place(x, pillows ? z : v.z), r: turn, side: q, far: w / 2 - q * x, floor: B.y, top: top + B.y, inset, step }
      }
      return { O: l.up || l.low ? p.clone() : p.clone().add(new T.Vector3(0, 0, -0.3 * s).applyAxisAngle(Y, r)), r }
    }
    /** Is somebody in this bed at that time? Only what began earlier counts. */
    inBed(bed, t) {
      const l = this.lies.filter(q => q.at < t).pop(), at = l ? l.at - 1e-4 : -1
      if (l ? l.up : this.num.lay.get(t) > -45) return false
      return this.liePlan(l ?? { up: true }, this.where(at, this.home?.p ?? this.position, this.home?.r ?? this.rotation.y)).bed === bed
    }
    /** What part of the movement is reached: a turn before it goes to bed, then the numbers of the table. */
    liePart(l, plan, x) {
      if (!plan.bed) return { x: l.low ? (l.up ? x * 0.4 : 0.5 + x * 0.5) : x }
      const first = l.up || l.sits ? 0 : 0.2, y = clamp((x - first) / (1 - first)), most = l.sits ? SITS : 1
      return { turn: first ? smooth(0, first * 1.1, x) : 1, x: l.up ? y * most : (1 - y) * most }
    }
    /** Moves the person along with it. p is where they were before. */
    lieMove(l, x, p, r) {
      const s = this.scale.y, plan = this.liePlan(l, { p, r }), q = this.liePart(l, plan, x)
      if (!plan.bed) {
        if (l.up && !l.low) p.addScaledVector(new T.Vector3(0, 0, 0.3 * s).applyAxisAngle(Y, r), calm(x))
        else p.lerp(plan.O, calm(x))
        return r
      }
      const k = BED(q.x), out = plan.side * (lerp(0, plan.far - plan.inset, k.side) + plan.step * k.rise)
      const at = plan.O.clone().add(new T.Vector3(out, 0, 0).applyAxisAngle(Y, plan.r)).setY(lerp(plan.top, plan.floor, smooth(0.4, SITS, q.x)))
      const turn = plan.r + plan.side * (PI / 2) * k.turn
      if (l.up) { p.lerp(at, smooth(0, 0.2, x)); return turnTo(r, turn, smooth(0, 0.2, x)) }
      p.lerp(at, q.turn)
      return turnTo(r, turn, q.turn)
    }
    /** How thick the body is under the hips when it lies. */
    flat(S) { return lerp(0.13, 0.1165 * this.fit, max(S.nL, S.nR)) }
    /** The head lies on what is under it: the floor, or a pillow it sinks into a little. */
    restHead(S) {
      const s = this.scale.y, st = this.st
      if (max(S.nL, S.nR) <= 0) return
      const c = new T.Vector3(0, 0, 0)
      S.up = 0
      for (const bed of st.beds ?? []) {
        const plan = this.parent === st.scene ? this.liePlan({ up: true }, { p: this.position, r: this.rotation.y }) : {}
        if (plan.bed === bed) S.up = plan.O.clone().sub(this.position).applyAxisAngle(Y, -this.rotation.y).z / s
      }
      c.set(0, 0.3, S.up - 0.7).applyMatrix4(this.matrixWorld)
      const y0 = this.getWorldPosition(new T.Vector3()).y, top = st.topAt(c.x, c.z, y0 + 0.35 * s, y0 - 0.02)
      const under = top === null ? 0 : max(0, top - y0 - 0.045) / s
      S.soft = top === null ? 0 : max(0, top - y0) / s
      const goal = under + lerp(0.1235, 0.116, clamp(abs(S.headY) / 60)) - this.flat(S)
      // Lower than the shoulders the head goes back, higher the upper back bends up with it.
      let lo = -1, hi = 1, bend_ = 0, face = 0
      for (let k = 0; k < 14; k++) {
        const u = (lo + hi) / 2
        bend_ = max(0, u) * 44
        face = u < 0 ? u * 24 : u * 18
        let z = 0
        for (let i = 0; i < 12; i++) z += sin(bend_ * smooth(0.35, 1, i / 12) * DEG) * 0.0471
        const a = ((bend_ + face) / 2) * DEG
        z += 0.05 * sin(a) + 0.006 * cos(a) + 0.086 * sin(face * DEG) + 0.012 * cos(face * DEG)
        z > goal ? (hi = u) : (lo = u)
      }
      S.hunch += bend_
      S.headP += face - 0.38 * bend_
    }
    /** The way down or up at a moment. S holds the pose before it in the first half and the one after it in the second. */
    lieNow(S, t) {
      const l = this.lies.find(q => t >= q.at && t < q.at + q.dur)
      if (!l) return
      const x = (t - l.at) / l.dur, s = this.scale.y, plan = this.liePlan(l, this.where(l.at - 1e-4, this.home?.p ?? this.position, this.home?.r ?? this.rotation.y)), q = this.liePart(l, plan, x), bed = plan.bed
      // Near both ends it is the pose itself.
      const w = max(1 - smooth(0, bed && !l.up ? 0.3 : 0.15, x), smooth(0.85, 1, x)), lying = S.lay < -1
      const local = v => v.sub(this.position).applyAxisAngle(Y, -this.rotation.y).multiplyScalar(1 / s)
      const F = at => (bed ? BED : l.up ? UP : DOWN)(clamp(at)), k = F(q.x), flat = 0.1165 * this.fit
      const base = local(plan.O.clone()), hips = new T.Vector3(), foot = {}
      let ground = base.y
      if (bed) {
        // The root goes along with the hips.
        ground = (plan.top - this.position.y) / s
        hips.set(0, lerp(ground + k.y, (plan.floor - this.position.y) / s + 0.917, k.rise), base.z * (1 - smooth(0, 0.3, q.x)))
      } else hips.set(0, k.y, base.z + k.z)
      if (k.y < 0.13) hips.y += (flat - 0.12) * smooth(0.14, 0.12, k.y)
      const lamS = lying ? S.lay : 0, own = lying ? new T.Vector3(0, this.flat(S), S.up ?? 0) : new T.Vector3(S.hx, S.hy, S.hz), H = new T.Vector3(S.hx, S.hy, S.hz)
      const lam = lerp(k.lam, lamS, w)
      for (const [n, i] of [['L', 1], ['R', -1]]) {
        // One foot goes a moment before the other.
        const f = F(q.x + (bed ? i * plan.side : i) * 0.022), v = new T.Vector3(i * 0.105, 0, 0)
        // A foot goes down only when it is past the edge.
        if (bed) {
          const wide = lerp(f.foot * s, plan.step, f.drop), floor_ = (plan.floor - this.position.y) / s + 0.085
          f.drop *= smooth(plan.far, plan.far + (plan.step - plan.inset) * 0.7, lerp(0, plan.far - plan.inset, f.side) + wide * sin(f.turn * PI / 2))
          // Short legs hang down from the edge.
          v.set(i * 0.105, lerp(ground + heel(f.toe), max(floor_, lerp(ground - 0.333, floor_, smooth(0, 0.4, k.rise))), f.drop), hips.z + (wide - plan.step * k.rise) / s)
        }
        else v.set(i * 0.105, heel(f.toe) + base.y, base.z + f.foot)
        if (bed && !l.up && q.turn < 1) v.y += 0.05 * max(0, sin((q.turn * 2 + (i > 0 ? 0 : 1)) * PI)) * (q.turn < 1 ? 1 : 0)
        foot[n] = { v, g: f.toe }
        const o = new T.Vector3(i * S[`f${n}x`], S[`f${n}y`], S[`f${n}z`])
        if (lying) o.sub(H).applyAxisAngle(X, lamS * DEG).add(own)
        v.lerp(o, w)
        foot[n].g = lerp(f.toe, S[`g${n}`] + lamS, w)
      }
      hips.lerp(own, w)
      const back = v => v.sub(hips).applyAxisAngle(X, -lam * DEG).add(H)
      for (const [n, i] of [['L', 1], ['R', -1]]) {
        const v = back(foot[n].v)
        S[`f${n}x`] = v.x * i
        S[`f${n}y`] = v.y
        S[`f${n}z`] = v.z
        S[`g${n}`] = foot[n].g - lam
      }
      const mine = { ...BASE, lean: k.lean, hunch: k.hunch, headP: k.head, nL: k.nL, nR: k.nR, oL: 12, oR: 12, cL: 0.15, cR: 0.15, eL: 40, eR: 40, aLx: 0.05, aRx: 0.05, aLy: -0.34, aRy: -0.34, aLz: 0.32, aRz: 0.32, seat: S.seat }
      for (const n of ['lean', 'hunch', 'tilt', 'side', 'twist', 'hipTurn', 'shrug', 'headP', 'headY', 'headR', 'knee', 'sit', 'aLx', 'aLy', 'aLz', 'eL', 'cL', 'pL', 'tL', 'rL', 'oL', 'nL', 'aRx', 'aRy', 'aRz', 'eR', 'cR', 'pR', 'tR', 'rR', 'oR', 'nR']) S[n] = lerp(mine[n], S[n], w)
      S.lay = lam || -1e-6
      S.hips = hips
      S.ground = lerp(ground, lying ? 0 : ground, w)
      S.plant = { w: 1 - w, x: 0.25, z: (bed ? hips.z - (plan.step / s) * k.rise : base.z) + k.hand, point: k.point }
    }
    /** A palm on the ground or on the bed: flat, softly open, the fingers where the arm goes. */
    palmDown(k, s, S, S0, W0, turn, fingers, E, pole, free) {
      const n = S[`n${k}`] * free, M = this.body.matrix, inv = M.clone().invert(), q = this.body.quaternion.clone().invert(), up = Y.clone().applyQuaternion(q), plant = S.plant
      const w = W0.clone().applyMatrix4(M)
      if (plant) w.lerp(new T.Vector3(s * plant.x, 0, plant.z), plant.w)
      w.y = (S.ground ?? 0) + 0.0205
      W0.lerp(w.applyMatrix4(inv), n)
      // The elbow stays above the ground.
      const p = pole.clone().normalize()
      for (let i = 0; i < 8; i++) {
        E = bend(S0, W0, UPPER, LOWER, p)
        if (E.clone().applyMatrix4(M).y > (S.ground ?? 0) + 0.048 * this.fit) break
        p.addScaledVector(up, 0.25)
      }
      const way = flatten(W0.clone().applyMatrix4(M).sub(E.clone().applyMatrix4(M)))
      if (plant) way.copy(new T.Vector3(0, 0, 1).applyAxisAngle(Y, turnTo(heading(way), s * plant.point * DEG, plant.w)))
      const y = way.applyQuaternion(q), z = up.clone().negate()
      turn = turn.clone().slerp(quat(y.clone().cross(z), y, z), n)
      fingers = mixed(fingers, [7, 3, 3, 3, 2.5, 3, 3, 3, -3, 3, 3, 3, -9, 4, 3, 3, 40, 3, 24, 2, 12, 2], n)
      // Under a steep arm the heel of the hand comes up before the wrist breaks.
      for (let i = 0; i < 2; i++) {
        const d = W0.clone().sub(E).normalize(), now = Y.clone().applyQuaternion(turn), bent = Math.acos(clamp(d.dot(now), -1, 1)), much = (bent - 1.05) * smooth(0, 0.3, n)
        if (much <= 0) break
        turn.premultiply(new T.Quaternion().slerp(new T.Quaternion().setFromUnitVectors(now, d), much / bent))
        W0.addScaledVector(up, 0.09 * sin(much))
        E = bend(S0, W0, UPPER, LOWER, p)
      }
      return { turn, fingers, E }
    }
    /** What the blanket of a bed has to know: who lies under it (up), and how far it is thrown back to the feet (off). */
    cover(bed, t) {
      const spot = p => { const v = p.clone().sub(bed.position).applyAxisAngle(Y, -bed.rotation.y); return { mid: v.x, hips: v.z } }
      let was = null
      if (this.parent !== this.st.scene) return was
      for (const l of this.lies) {
        if (t < l.at) break
        const plan = this.liePlan(l, this.where(l.at - 1e-4, this.home?.p ?? this.position, this.home?.r ?? this.rotation.y))
        if (plan.bed !== bed) { was = null; continue }
        // Knees that come up lift it. Whoever lies down pulls it up last.
        const x = min(1.3, (t - l.at) / l.dur), s = this.scale.y, foot = BED(this.liePart(l, plan, clamp(x)).x).foot, in_ = l.up ? 1 : smooth(0.7, 0.8, x)
        const up = l.up ? 1 - smooth(0.12, 0.34, x) : smooth(0.8, 0.9, x), off = max(was?.off ?? 0, l.up ? smooth(0, 0.26, x) : smooth(0.12, 0.36, x)) * (l.up ? 1 : 1 - smooth(0.88, 1.2, x))
        was = { up, off, x: l.up ? 9 : x, knee: in_ * (sqrt(max(0, 0.154 - (foot / 2) ** 2)) + 0.02) * s, at: (foot / 2 + 0.03) * s, ...spot(plan.O) }
      }
      if (was || this.num.lay.get(t) > -45) return was
      const plan = this.liePlan({ up: true }, this.where(t, this.home?.p ?? this.position, this.home?.r ?? this.rotation.y))
      return plan.bed === bed ? { up: 1, off: 0, x: 9, knee: 0, at: 0, ...spot(plan.O) } : null
    }

    /** In a car: on the cushion, the back against the backrest, the feet on the floor or at the pedals, the head where it looked. */
    inCar(S) {
      const s = this.scale.y, c = this.parent.fitTo(s), drives = this.parent.wheel ? 1 : 0
      const look = S.tilt + 0.38 * (S.lean + S.hunch) + S.headP, stood = smooth(0.7, 0.9, S.hy)
      S.lay = S.nL = S.nR = 0
      S.tilt = -c.tilt
      S.lean = 0
      S.hunch = clamp(S.hunch, 8, 30)
      S.headP = look - S.tilt - 0.38 * S.hunch
      S.hy = c.top / s + 0.109
      S.hz = (c.z - 0.155) / s - 0.16 * Math.tan(c.tilt * DEG) + (0.105 * this.fit) / cos(c.tilt * DEG)
      // Legs that are too short for the floor lie on the seat.
      const leg = 0.76, far = c.feet / s - (drives ? 0 : 0.05 / s) - S.hz, down = S.hy - 0.055 - this.parent.rise / s - 0.09, short = smooth(leg * 0.98, leg * 1.12, hypot(far, down))
      for (const k of ['L', 'R']) {
        S[`f${k}x`] = drives ? 0.1 : 0.11
        S[`f${k}y`] = lerp(this.parent.rise / s + (drives ? heel(34) + 0.005 : 0.092), c.top / s + 0.1, short)
        S[`f${k}z`] = S.hz + lerp(far, leg, short)
        S[`g${k}`] = lerp(drives ? -34 : -5, -25, short)
        S[`o${k}`] = 6
        // Hands that would hang down lie on the thighs.
        S[`r${k}`] = max(S[`r${k}`], stood * smooth(-0.4, -0.48, S[`a${k}y`]))
      }
      S.knee = drives ? 20 : 8
    }
    /** Whoever drives has both hands around the wheel, until another pose takes them away. */
    atWheel(name, at, dur) {
      const wheel = this.parent?.wheel
      if (!wheel || !name) return
      const good = this.good(wheel), on = good.grabs.filter(k => k.who === this && k.until > 1e8)
      if (name !== 'drive') return void on.forEach(k => (k.until = at))
      if (on.length) return
      const a = 68 * DEG
      for (const s of ['L', 'R']) {
        const x = s === 'L' ? 1 : -1, from = at <= 0 ? -2 : at + dur
        good.grabs.push({ who: this, s, at: from, dur: max(0.4, dur), until: 1e9, way: 'hold', both: true, o: {}, make: () => fit(good, s, new T.Vector3(-x * cos(a), sin(a), 0), new T.Vector3(-x * sin(a), -cos(a), 0), { at: new T.Vector3(x * sin(a) * RIM, cos(a) * RIM, 0), close: 'wrap', lean: -20, scale: this.spotAt(from).s }) })
      }
    }

    layout(S, t, walk, phase, run, spin = null) {
      if (this.bar) this.underBar(S, t, walk)
      if (S.pad > 0) this.onPad(S)
      if (this.parent?.fitTo) this.inCar(S)
      if (S.lay < -1) this.restHead(S)
      if (this.lies?.length) this.lieNow(S, t)
      this.under = S.soft ?? null
      const g = t + this.st.global0 + this.seed * 1.3
      const breath = sin(g * 1.7)
      const foot = {}
      const arm = {}
      this.inArms(S, t)
      for (const [k, s, off] of [['L', 1, 0], ['R', -1, 0.5]]) {
        const f = { x: S[`f${k}x`] * s, y: S[`f${k}y`], z: S[`f${k}z`], pitch: S[`g${k}`], out: S[`o${k}`] }
        const a = this.swung(k, t, { x: S[`a${k}x`], y: S[`a${k}y`], z: S[`a${k}z`], e: S[`e${k}`], c: S[`c${k}`] })
        if (walk > 0) {
          const c = (((phase + off + 0.25) % 1) + 1) % 1
          const A = (this.stride || 1.36) / 4
          const st = run ? 0.38 : 0.56
          let z, y = 0, pit = 0
          if (c < st) {
            const u = c / st
            z = lerp(A * (run ? 0.8 : 1.1), -A * (run ? 0.9 : 1.1), u)
            pit = u < 0.18 ? lerp(-20, 0, u / 0.18) : u > 0.62 ? lerp(0, 34, (u - 0.62) / 0.38) : 0
            y = u > 0.62 ? 0.065 * ((u - 0.62) / 0.38) : 0
          } else {
            const u = (c - st) / (1 - st)
            const q = u * u * (3 - 2 * u)
            z = lerp(-A * (run ? 0.9 : 1.1), A * (run ? 0.8 : 1.1), q)
            y = 0.065 * (1 - u) + sin(u * PI) * (run ? 0.3 : 0.085)
            pit = lerp(34 + (run ? 26 : 10) * sin(u * PI), -20, q)
          }
          f.z = lerp(f.z, z, walk)
          f.y = lerp(f.y, 0.085 + y, walk)
          f.pitch = lerp(f.pitch, pit, walk)
          f.x = lerp(f.x, s * 0.055, walk)
          f.out = lerp(f.out, 5, walk)
          // Each arm swings with the leg of the other side.
          const sw = -cos((phase + off + 0.25) * PI * 2) * (run ? 0.26 : 0.17)
          if (run) {
            a.x = lerp(a.x, 0.02, walk)
            a.y = lerp(a.y, -0.24 + max(0, sw) * 0.35, walk)
            a.z = lerp(a.z, 0.16 + sw * 0.95, walk)
            a.c = lerp(a.c, 0.85, walk)
          } else {
            // Arms that hang swing along, and stop it little by little when they are lifted.
            const loose = walk * smooth(-0.34, -0.45, a.y)
            a.z = lerp(a.z, 0.05 + sw, loose)
            a.y = lerp(a.y, -0.515 + abs(sw) * 0.2, loose)
          }
        }
        foot[k] = f
        arm[k] = a
      }
      if (spin) {
        // A foot stays on its spot until it is lifted and set down in the new direction; the chest goes first.
        S.twist += (spin.soon - spin.done) * spin.a / DEG * 0.8
        for (const [k, off] of spin.a > 0 ? [['L', 0], ['R', 0.5]] : [['R', 0], ['L', 0.5]]) {
          const w = clamp(spin.x * 1.04) * spin.n, i = min(spin.n - 1, floor(w)), u = clamp((w - i - off * 0.92) / 0.54), f = foot[k]
          const b = ((i + smooth(0, 1, u)) / spin.n - spin.done) * spin.a, x = f.x, z = f.z
          f.x = x * cos(b) + z * sin(b)
          f.z = z * cos(b) - x * sin(b)
          f.out += (b / DEG) * (k === 'L' ? 1 : -1)
          f.y += 0.05 * sin(u * PI)
          f.pitch += 14 * sin(u * PI)
        }
      }
      const bob = walk * (run ? 0.045 * -cos(phase * PI * 4 + 0.6) - 0.03 : 0.02 * -cos(phase * PI * 4 + 0.4) - 0.018)
      const hipTurn = S.hipTurn + walk * sin(phase * PI * 2) * (run ? 9 : 6)
      const lean = S.lean + walk * (run ? 13 : 3) + breath * 0.25
      const twist = S.twist - walk * sin(phase * PI * 2) * (run ? 17 : 11)
      const H = new T.Vector3(S.hx, S.hy + bob, S.hz)
      const B = this.body
      if (S.lay) {
        // Lying down: the whole body turns around the hips.
        const a = S.lay * DEG, hips = S.hips ?? new T.Vector3(0, S.hy * cos(a) + this.flat(S) * sin(abs(a)), (S.up ?? 0) * sin(abs(a)))
        B.rotation.x = a
        B.position.copy(hips).sub(new T.Vector3(S.hips ? S.hx : 0, S.hy, S.hips ? S.hz : 0).applyAxisAngle(X, a))
        if (S.slip) (B.position.y += S.slip.y), (B.position.z += S.slip.z)
      } else {
        B.rotation.x = 0
        B.position.set(0, 0, 0)
      }
      const skin = this.skin, P = this.p
      const q0 = new T.Quaternion().setFromEuler(new T.Euler(S.tilt * DEG, hipTurn * DEG, 0, 'YXZ'))
      // The spine: short steps up, each a little more bent.
      const up = Y.clone().applyQuaternion(q0)
      const spine = []
      const L = 0.565, n = 12
      const c = H.clone()
      for (let k = 0; k <= n; k++) {
        const f = k / n
        const q = new T.Quaternion().setFromEuler(new T.Euler((S.tilt + lean * smooth(0, 0.7, f) + S.hunch * smooth(0.35, 1, f)) * DEG, (hipTurn + (twist - hipTurn * 0.6) * f) * DEG, -S.side * f * DEG, 'YXZ'))
        spine.push({ p: c.clone(), q })
        c.addScaledVector(up.set(0, 1, 0).applyQuaternion(q), L / n)
      }
      const at = f => {
        const x = clamp(f) * n, i = min(n - 1, floor(x)), u = x - i
        const a = spine[i], b = spine[i + 1]
        return { p: a.p.clone().lerp(b.p, u).addScaledVector(Y.clone().applyQuaternion(b.q), f < 0 ? f * L : 0), q: a.q.clone().slerp(b.q, u) }
      }
      const fat = this.fit, body = this.o.build ?? 1
      const ring = (part, v, f, a, b, zoff, drop = 0, sq = 2.35) => {
        const { p, q } = at(f)
        const e = 2 / sq
        const o = new T.Vector3()
        for (let u = 0; u < part.nu; u++) {
          const th = -(u / part.nu) * PI * 2
          const cx = cos(th), sz = sin(th)
          const x = a * Math.sign(cx) * abs(cx) ** e
          // Shoulders slope: the sides of the top rings hang lower than the middle.
          o.set(x, drop * -((abs(cx)) ** 1.6), b * Math.sign(sz) * abs(sz) ** e + zoff).applyQuaternion(q).add(p)
          skin.set(part, v, u, o.x, o.y, o.z)
        }
      }
      const bre = 1 + breath * 0.008
      const w = body
      const rowsT = [[-0.10, 0.05, 0.04, 0], [-0.098, 0.15 * w, 0.108 * w, 0], [-0.06, 0.158 * w, 0.114 * w, 0], [0.0, 0.159 * w, 0.116 * w, 0.001], [0.1, 0.154 * w, 0.113 * w, 0.003], [0.22, 0.149 * w, 0.11 * w, 0.005], [0.34, 0.153 * w, 0.113 * w, 0.007], [0.46, 0.163 * w * bre, 0.118 * w * bre, 0.009], [0.57, 0.173 * w * bre, 0.121 * w * bre, 0.009], [0.67, 0.178 * w * bre, 0.12 * w * bre, 0.007], [0.75, 0.183 * w, 0.115 * w, 0.004, 0], [0.82, 0.187 * w, 0.108 * w, 0.0, 0.002], [0.875, 0.176 * w, 0.096, -0.004, 0.009], [0.92, 0.143, 0.083, -0.006, 0.014], [0.955, 0.104, 0.072, -0.006, 0.012], [0.98, 0.074, 0.062, -0.004, 0.006], [1.0, 0.0585, 0.056, -0.002, 0.002], [0.99, 0.049, 0.048, -0.002, 0]]
      rowsT.forEach(([f, a, b, z, d], v) => ring(P.top, v, f, a * lerp(fat, 1, smooth(0.7, 0.95, f)), b * lerp(fat, 1, smooth(0.7, 0.95, f)), z, (d || 0) * 1.6 - (S.shrug > 0 ? S.shrug * smooth(0.6, 0.85, f) * 0.6 : 0)))
      ;[[-0.215, 0.001, 0.001], [-0.21, 0.07, 0.058], [-0.185, 0.115, 0.085], [-0.14, 0.146, 0.104], [-0.08, 0.155, 0.11], [0, 0.152, 0.106], [0.1, 0.13, 0.09], [0.12, 0.02, 0.02]].forEach(([f, a, b], v) => ring(P.hip, v, f, a * w, b * w, 0))

      const trunk = (this.trunk = trunkOf(spine, fat, w))
      const top = at(1)
      const nq = top.q.clone()
      const uL = 0.4, lL = 0.385
      const legs = {}
      ;['L', 'R'].forEach((k, i) => {
        const s = i ? -1 : 1, f = foot[k]
        const A = new T.Vector3(s * 0.082 * w, -0.055, 0).applyQuaternion(q0).add(H)
        // On a seat that is high for these legs the heels come up, and then the feet hang.
        const over = S.sit > 0 && !S.drop ? max(0, S.seat + 0.052 - lL - f.y) * S.sit : 0
        if (over > 0.004 && S.step) (f.y = lerp(f.y, S.step + 0.088, S.sit)), (f.z = lerp(f.z, S.stepZ, S.sit)), (f.x = lerp(f.x, s * 0.056, S.sit)), (f.out *= 1 - 0.7 * S.sit)
        else if (over > 0) (f.y += over), (f.pitch += min(30, over * 420))
        const C = new T.Vector3(f.x, f.y, f.z), kn = (S.knee + S[`w${k}`]) * DEG
        const K = bend(A, C, uL, lL, new T.Vector3(s * sin(kn), lerp(0.12, 1.1, smooth(0.15, 0.3, C.z - A.z) * smooth(0.32, 0.16, A.y)), cos(kn)))
        legs[k] = { A, K, C }
      })
      // The arms as the pose alone has them. Things that are carried go by this; the hands on them are worked out after.
      const yaw = new T.Quaternion().setFromEuler(new T.Euler(0, twist * DEG, 0))
      const free = {}
      ;['L', 'R'].forEach((k, i) => {
        const s = i ? -1 : 1, A = arm[k], sh = at(0.835)
        const S0 = new T.Vector3(s * 0.153 * w, -0.034 + S.shrug, -0.004).applyQuaternion(sh.q).add(sh.p)
        const W0 = new T.Vector3(A.x * s, A.y, A.z).applyQuaternion(yaw).add(S0)
        const E = bend(S0, W0, UPPER, LOWER, elbow(A, s, W0.y - S0.y, yaw))
        free[k] = { S0, W0, E, ...wristOf(W0.clone().sub(E).normalize(), S[`p${k}`], s, yaw) }
      })
      // For somebody else's arms, which are worked out before or after this body: where the shoulders and the head are.
      const lookQ = nq.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler((-(lean + S.hunch) * 0.62 + S.headP) * DEG, S.headY * DEG, -S.headR * DEG, 'YXZ')))
      this.joints = { L: free.L.S0, R: free.R.S0 }
      this.skull = { position: top.p.clone().add(new T.Vector3(0, 0.05, 0.006).applyQuaternion(nq)).add(new T.Vector3(0, 0.086, 0.012).applyQuaternion(lookQ)), quaternion: lookQ, scale: { x: this.o.headSize ?? 1.18 } }
      this.body.updateMatrixWorld(true)
      if (S.bar) this.putBar(S.bar)
      const BM = this.body.matrixWorld, bq = new T.Quaternion(), bs = new T.Vector3()
      BM.decompose(new T.Vector3(), bq, bs)
      const out = v => v.clone().applyMatrix4(BM)
      const chest = at(0.7)
      // The head as the pose has it. Who drinks holds it like that; otherwise it follows what they look at.
      const headQ0 = nq.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler((-(lean + S.hunch) * 0.62 + S.headP) * DEG, S.headY * DEG, -S.headR * DEG, 'YXZ')))
      const neckAt = q => top.p.clone().add(new T.Vector3(0, 0.05, 0.006).applyQuaternion(nq.clone().slerp(q, 0.5)))
      const headAt = q => neckAt(q).add(new T.Vector3(0, 0.086, 0.012).applyQuaternion(q))
      const big = this.o.headSize ?? 1.18
      const kneeUp = S.lay ? 0 : smooth(0.16, 0.28, min(legs.L.K.y - legs.L.A.y, legs.R.K.y - legs.R.A.y)) * smooth(0.45, 0.3, S.hy)
      this.legs = legs
      this.frame = {
        kneeUp, knees: legs, down: S.lay ? 0 : smooth(0.89, 0.76, S.hy) * (1 - S.sit), sh: { L: out(free.L.S0), R: out(free.R.S0) },
        sit: S.sit, rest: { L: S.rL, R: S.rR }, face: flatten(new T.Vector3(0, 0, 1).applyQuaternion(headQ0).applyQuaternion(bq)),
        s: bs.x, q: bq, walk, phase, rise: chest.p.y - 1.312, fore: chest.p.z, low: S.lay ? 0 : smooth(0.74, 0.6, this.num.hy.get(t)),
        ahead: flatten(new T.Vector3(0, 0, 1).applyQuaternion(yaw).applyQuaternion(bq)),
        // Which way the forearm comes when the wrist is at a point.
        forearm: (k, wrist) => {
          const s = k === 'L' ? 1 : -1, w = this.body.worldToLocal(wrist.clone()), S0 = free[k].S0
          const E = bend(S0, w, UPPER, LOWER, holdPole(elbow(arm[k], s, w.y - S0.y, yaw), s, yaw, 1, w.y - S0.y, hypot(w.x - S0.x, w.z - S0.z)))
          return w.sub(E).applyQuaternion(bq).normalize()
        },
        eye: out(top.p.clone().add(new T.Vector3(0, 0.16, 0.13).applyQuaternion(nq))),
        mouth: out(headAt(headQ0).add(new T.Vector3(0, -0.049, onFace(this.head.userData.face, 0, -0.049)).multiplyScalar(big).applyQuaternion(headQ0))),
        arm: Object.fromEntries(['L', 'R'].map(k => [k, { A: arm[k], W: out(free[k].W0), q: bq.clone().multiply(quat(free[k].y.clone().cross(free[k].palm), free[k].y, free[k].palm)) }])),
      }
      const gaze = () => {
      const headQ = headQ0.clone(), bow = (S.tilt + lean + S.hunch) * DEG
      // Looking at something: the head goes from one thing to the next, within what a neck can do.
      const seen = neckAt(headQ0)
      for (const l of this.looks) {
        if (t < l.at) break
        let goal = headQ0
        if (l.target) {
          const d = this.body.worldToLocal(l.target.isPerson && l.target.frame ? l.target.frame.eye.clone() : vec(l.target)).sub(seen)
          // What is behind somebody is not looked at: the head comes back to the front before it would flip over.
          const side = turnTo(0, atan2(d.x, d.z) - twist * DEG, 1), yaw_ = clamp(side, -1.1, 1.1) * (1 - smooth(1.9, 2.7, abs(side))), low = 0.66 * (1 - 0.42 * abs(yaw_) / 1.1)
          goal = headQ0.clone().slerp(new T.Quaternion().setFromEuler(new T.Euler(clamp(-atan2(d.y - 0.1, hypot(d.x, d.z)), min(bow, 0) - 0.8, max(bow, 0) + low), yaw_ + twist * DEG, 0, 'YXZ')), 1 - smooth(1.9, 2.7, abs(side)))
        }
        headQ.slerp(goal, smooth(l.at, l.at + l.dur, t))
      }
      headQ.slerp(headQ0, this.sipping(t))
      return headQ
      }
      const neckFor = headQ => {
      // A head that goes down comes forward, so that the chin stays outside the collar.
      const down = max(0, -new T.Vector3(0, 0, 1).applyQuaternion(headQ).applyQuaternion(nq.clone().invert()).y)
      return neckAt(headQ).add(new T.Vector3(0, 0.014, 0.03).multiplyScalar(down * (1 - this.sipping(t))).applyQuaternion(nq))
      }
      /** Where the head is and how it is turned at this moment, in the world. */
      this.headNow = () => {
        const q = gaze()
        return { p: out(neckFor(q).add(new T.Vector3(0, 0.086, 0.012).applyQuaternion(q))), q: bq.clone().multiply(q), s: bs.x * big }
      }
      this.finish = () => {
      const headQ = gaze(), neckTop = neckFor(headQ)
      const nn = P.neck.nv
      for (let v = 0; v < nn; v++) {
        const f = v / (nn - 1)
        const p = top.p.clone().addScaledVector(Y.clone().applyQuaternion(nq), -0.045).lerp(neckTop.clone().add(new T.Vector3(0, 0.03, 0.0).applyQuaternion(headQ)), f)
        const o = new T.Vector3()
        for (let u = 0; u < NU; u++) {
          const r = lerp(0.05, 0.043, f)
          o.set(CS[u][0] * r, 0, -CS[u][1] * r * 1.05).applyQuaternion(nq).add(p)
          skin.set(P.neck, v, u, o.x, o.y, o.z)
        }
      }
      this.head.position.copy(neckTop).add(new T.Vector3(0, 0.086, 0.012).applyQuaternion(headQ))
      this.head.quaternion.copy(headQ)
      this.head.scale.setScalar(big)

      const lies = this.lying(S, free, trunk, yaw, t), bodies = this.around(t)
      let left = null
      // Arms.
      ;['L', 'R'].forEach((k, i) => {
        const s = i ? -1 : 1
        const A = arm[k]
        const S0 = free[k].S0.clone()
        const W0 = free[k].W0.clone()
        let grip = 0
        // How far the hand has left the lap for somebody's shoulder or a handle.
        let away = 0
        let reachDir = null
        let aim = null
        const touch = S[`t${k}`]
        let faceDir = null
        if (touch > 0.001) {
          // The hand comes up from below and rests on the face, wherever the head has turned.
          const spot = new T.Vector3(S.tx * s, S.ty, S.tz).multiplyScalar(this.head.scale.x).applyQuaternion(this.head.quaternion).add(this.head.position)
          faceDir = this.head.position.clone().sub(spot).normalize()
          const from = new T.Vector3(s * 0.1, -0.5, 0.16).applyQuaternion(yaw).add(S0)
          const d = spot.clone().sub(from).normalize()
          W0.lerp(spot.addScaledVector(d, -0.066), touch)
        }
        for (const q of lies[k]) W0.copy(arc(S0, W0, q.W, q.x, s))
        for (const rr of this.reaches) {
          if (rr.s !== k || t < rr.at) continue
          const x = this.onWay(rr, t)
          if (x <= 0) continue
          const over = this.overShoulder(rr, x, W0, S0, s, yaw) ?? this.onHandle(rr, x, W0, S0, s, yaw)
          if (over) {
            lies[k] = [...lies[k].map(q => ({ ...q, x: q.x * (1 - x), turn: q.turn * (1 - x) })), over]
            away = max(away, smooth(0, 0.4, x))
            continue
          }
          const goal = this.goalOf(rr, out(S0))
          this.body.worldToLocal(goal)
          // The palm arrives, not the wrist.
          const d = goal.clone().sub(S0).normalize()
          aim = { goal: goal.clone(), base: W0.clone(), x }
          W0.lerp(goal.addScaledVector(d, -0.075), x)
          if (rr.curl !== undefined) A.c = lerp(A.c, rr.curl, x)
          grip = x
          reachDir = d
        }
        const pole = elbow(A, s, W0.y - S0.y, yaw)
        if (touch > 0.001) pole.lerp(new T.Vector3(s * 0.45, -1, 0.05).applyQuaternion(yaw), touch)
        for (const q of lies[k]) pole.normalize().lerp(q.pole.clone().normalize(), q.x * (1 - grip))
        const wave = k === 'R' ? S.waving * (1 - S.ownR) * (1 - grip) : 0
        if (wave > 0) pole.normalize().lerp(new T.Vector3(-0.45, -0.85, -0.2).applyQuaternion(yaw), wave)
        let E = bend(S0, W0, UPPER, LOWER, pole)
        // The hand points where the forearm points, so the wrist is moved until the palm is on the spot.
        for (let n = 0; aim && n < 4; n++) {
          const d = W0.clone().sub(E).normalize()
          W0.copy(aim.base).lerp(aim.goal.clone().addScaledVector(d, -0.075), aim.x)
          E = bend(S0, W0, UPPER, LOWER, pole)
        }
        // Nothing of the arm goes through the own body.
        const on = lies[k].reduce((x, q) => max(x, q.near ?? q.x), 0) * (1 - grip), own = bodies, clear = lies[k].reduce((x, q) => min(x, q.clear ?? 1), 1)
        for (let n = 0; n < 2; n++) {
          const y = W0.clone().sub(E).normalize()
          for (const q of lies[k]) y.lerp(q.y, q.turn * (1 - grip)).normalize()
          this.keepOut(W0, y, own, max(on, touch), 1 - 0.75 * lies[k].reduce((x, q) => max(x, q.fist ? q.x : 0), 0))
          pole.normalize().lerp(clearOf(S0, W0, pole, this.girth(0.7), own), clear)
          E = bend(S0, W0, UPPER, LOWER, pole)
          // The right arm passes in front of the left one.
          if (left) W0.addScaledVector(Z.clone().applyQuaternion(yaw), clashOf(left, { E, W: W0, y, r: this.girth(0.8) }) * (1 - grip))
          if (left) E = bend(S0, W0, UPPER, LOWER, pole)
        }
        const f = wristOf(W0.clone().sub(E).normalize(), S[`p${k}`], s, yaw, faceDir, touch, reachDir, grip)
        let turn = quat(f.y.clone().cross(f.palm), f.y, f.palm)
        let fingers = curled(A.c, 0.12, S[`i${k}`] > 0.5)
        if (wave > 0) {
          // The lower arm swings from the elbow, twice a second, and the hand comes a little after it.
          const ahead = Z.clone().applyQuaternion(yaw), beat = g * PI * 4, d = W0.clone().sub(E).applyAxisAngle(ahead, 0.24 * wave * sin(beat))
          W0.copy(E).add(d)
          const y = d.normalize().applyAxisAngle(ahead, 0.16 * wave * sin(beat - 0.7))
          turn = between(f, y, inwards(y, s, yaw).applyAxisAngle(y, s * PI / 2), wave, s, yaw)
        }
        for (const q of lies[k]) (turn = between(f, q.y, q.palm, q.turn * (1 - grip), s, yaw)), (fingers = mixed(fingers, q.fingers, q.turn * (1 - grip)))
        // Resting: the palm lies on the thigh and the fingers go towards the knee.
        const rest = S[`r${k}`] * (1 - touch) * (1 - grip) * (1 - away)
        if (rest > 0) {
          const { A: hip, K, C } = legs[k]
          const y = K.clone().sub(hip).normalize(), n = new T.Vector3(0, 1, 0).addScaledVector(y, -y.y).normalize(), along = y.clone()
          let cup = 0
          const pole_ = new T.Vector3(s * 0.42, -0.3, -1).applyQuaternion(yaw), steep = smooth(0.45, 0.72, y.y)
          let at_, z
          if (S.desk > 0) {
            // At a table: both hands lie on it, just behind the edge.
            n.set(0, 1, 0)
            const [dx, dz] = this.deskOff?.[k] ?? [0, 0]
            at_ = new T.Vector3(s * (0.105 + dx), S.desk + 0.0165, S.deskZ + 0.125 + dz + (s < 0 ? 0.02 : 0))
            y.set(-s * 0.55, 0, 1).normalize()
            pole_.set(s * 0.75, -0.55, -0.4)
          } else if (steep > 0.5) {
            // Knees up on the ground: the hands lie around the shins, one over the other.
            const mid = ['L', 'R'].map(q => legs[q].K.clone().lerp(legs[q].C, 0.3)).reduce((a, b) => a.add(b)).multiplyScalar(0.5), shin = K.clone().sub(C).normalize()
            n.set(0, 0, 1).addScaledVector(shin, -shin.z).normalize()
            at_ = mid.addScaledVector(n, 0.079 + (s < 0 ? 0.027 : 0)).add(new T.Vector3(s * 0.03, s < 0 ? 0.012 : -0.008, 0))
            y.set(-s, -0.22, 0).addScaledVector(n, -y.dot(n)).normalize()
            pole_.set(s, -0.55, -0.35).applyQuaternion(yaw)
            E = bend(S0, at_.clone().addScaledVector(y, -0.06), UPPER, LOWER, pole_)
          } else {
            at_ = hip.clone().addScaledVector(y, S.rAt).addScaledVector(n, lerp(0.083, 0.066, S.rAt / 0.4) + 0.0165).add(new T.Vector3(s * 0.012, 0, 0).applyQuaternion(yaw))
            // The hand goes on where the forearm comes from; nothing kinks at the wrist.
            for (let q = 0; q < 3; q++) {
              E = bend(S0, at_.clone().addScaledVector(y, -0.06), UPPER, LOWER, pole_)
              const d = at_.clone().addScaledVector(y, -0.06).sub(E)
              d.addScaledVector(n, -d.dot(n)).normalize()
              y.copy(along).lerp(d, d.dot(along) > 0.5 ? 0.85 : 0.5).normalize()
            }
            const knee = smooth(0.12, 0.36, along.y)
            if (knee > 0) {
              // The thigh goes up to a raised knee: the hand lies on top of it, the fingers over the front.
              n.lerp(new T.Vector3(0, 1, 0), knee).normalize()
              at_.lerp(K.clone().addScaledVector(n, 0.056).addScaledVector(along, -0.022).add(new T.Vector3(s * 0.008, 0, 0)), knee)
              y.addScaledVector(n, -y.dot(n)).normalize()
              cup = knee
            }
          }
          W0.lerp(at_.addScaledVector(y, -0.06), rest).addScaledVector(n, 0.075 * sin(PI * rest))
          z = n.clone().negate()
          turn.slerp(quat(y.clone().cross(z), y, z), rest)
          fingers = mixed(fingers, [6, 9, 12, 8, 2, 8, 12, 8, -3, 8, 13, 8, -8, 10, 14, 9, 38, 6, 20, 10, 6, 8].map((v, i) => (i < 16 && i % 4 ? v + [0, 24, 26, 14][i % 4] * cup : v)), rest)
          E = bend(S0, W0, UPPER, LOWER, pole.clone().normalize().lerp(pole_.normalize(), rest))
          // A tall person on a low seat: the heel of the hand comes up before the wrist breaks.
          const d = W0.clone().sub(E).normalize(), now = new T.Vector3(0, 1, 0).applyQuaternion(turn), bent = Math.acos(clamp(d.dot(now), -1, 1))
          if (bent > 0.7) turn.premultiply(new T.Quaternion().slerp(new T.Quaternion().setFromUnitVectors(now, d), (bent - 0.7) / bent))
        }
        if (S[`n${k}`] > 0.001) ({ turn, fingers, E } = this.palmDown(k, s, S, S0, W0, turn, fingers, E, pole, (1 - touch) * (1 - grip) * (1 - away)))
        // A hand that takes, holds or lets go of something follows the thing.
        for (const g of this.st.goods.values()) for (const q of g.grabs) {
          if (q.who !== this || q.s !== k || !q.f || t < q.at - q.dur) continue
          // The hand that gave stays a moment, still in the shape of the thing, before it goes home.
          const gone = q.until + (q.gave ? 0.22 : 0.1)
          const x = swing(q.at - q.dur, q.at, t) * (1 - swing(gone, gone + 0.62, t))
          const fresh = closing(mixed(fingers, q.f.open, smooth(q.at - q.dur * 0.92, q.at - q.dur * 0.3, t)), q.f.closed, q.at - q.dur * 0.2, q.at + 0.02, t)
          if (q.f2) fingers = mixed(mixed(mixed(fresh, q.f2.open, 0.35 * smooth(q.at + 0.2, q.at + 0.4, t)), q.f2.closed, smooth(q.at + 0.42, q.at + 0.74, t)), q.f.closed, this.undone(q, t))
          else           fingers = q.f.alone && q.deal ? mixed(fresh, q.f.alone.closed, smooth(q.deal.end + 0.06, q.deal.end + 0.24, t)) : fresh
          fingers = mixed(mixed(fingers, q.f.open, smooth(q.until - 0.1, q.until + 0.1, t)), curled(A.c), smooth(q.until + 0.2, q.until + 0.62, t))
          if (x <= 0) continue
          const goal = this.handOn(g, q, S0, q.gave && t > q.until ? q.gave.pose() : g.now, t)
          // On the last stretch it comes from the side of the palm, so that the fingers go around the thing and not through it.
          const off = 1 - (1 - smooth(q.at - q.dur * 0.06, q.at - q.dur * 0.42, t)) * (1 - smooth(q.until + 0.04, q.until + 0.36, t))
          if (off > 0) {
            const [dy, dz] = q.f.kind === 'top' ? [0.0, 0.07] : q.f.kind === 'slap' ? [0.02, 0.2] : q.f.kind === 'flat' ? [0.075, 0.012] : q.f.free ? [0.02, 0.06] : [0.05, 0.062]
            goal.w.addScaledVector(goal.y, -dy * off).addScaledVector(goal.z, -dz * off)
          }
          // It rises a little on its way and the wrist turns a moment after the arm.
          const way = W0.distanceTo(goal.w)
          W0.lerp(goal.w, x)
          if (x < 1 && S.hy < 0.86 && !S.sit && q.way !== 'meet') {
            // On the way down to the ground the hand goes around the own thigh.
            const out_ = this.outOfLegs(W0.clone(), 0.045, new T.Vector3(s * 0.55, 0.25, 0.8).normalize())
            W0.lerp(out_, smooth(0, 0.08, x) * smooth(1, 0.86, x))
          }
          if (q.at > 0) W0.y += min(0.07, way * 0.16) * sin(PI * x) * (q.f.kind === 'slap' ? 0 : 1)
          if (q.at > 0 && x > 0 && x < 1 && q.f.kind !== 'slap' && q.way !== 'meet') {
            // The hand goes over the edge of a table, not through it.
            const fly = smooth(1, 0.8, x) * smooth(0, 0.1, x), P0 = W0.clone().addScaledVector(goal.y, 0.07).applyMatrix4(BM)
            const cap_ = max(1.16, out(goal.w).y + 0.1), tips = W0.clone().addScaledVector(goal.y, 0.15).applyMatrix4(BM)
            const tops = fly > 0 ? [P0, tips].map(v => this.st.clearOf(v.x, v.y - 0.02 * bs.x, v.z, 0.08 * bs.x, g.g, cap_)).filter(v => v !== null) : [], top_ = tops.length ? max(...tops) : null
            if (top_ !== null) W0.y += (max(0, top_ + 0.05 * bs.x - P0.y) / bs.x) * fly
          }
          const late = span(q.at - q.dur + 0.05, q.at + 0.02, t) * (1 - span(gone + 0.04, gone + 0.66, t))
          turn = turn.clone().slerp(goal.q, late)
          // Near its full length an empty arm slows down and never snaps straight.
          if (x < 1) {
            const v = W0.clone().sub(S0), l = v.length(), soft = (UPPER + LOWER) * 0.96, room = (UPPER + LOWER) * 0.04
            if (l > soft) W0.copy(S0).addScaledVector(v, lerp(1, (soft + room * (1 - exp(-(l - soft) / room))) / l, smooth(0, 0.25, x) * (1 - x ** 6)))
          }
          const want = W0.clone()
          const miss = want.distanceTo(S0) - (UPPER + LOWER) * 0.985
          if (miss > 0) S0.addScaledVector(want.clone().sub(S0).normalize(), min(0.07, miss) * x)
          const p2 = holdPole(pole, s, yaw, x, W0.y - S0.y, hypot(W0.x - S0.x, W0.z - S0.z))
          E = bend(S0, W0, UPPER, LOWER, p2)
          // An arm that is too short keeps the thing in the hand: the thing comes along.
          q.short = x > 0.999 && t < q.until ? want.distanceTo(W0) : 0
          if (x > 0.999 && t < q.until && want.distanceTo(W0) > 0.0015 && !g.grabs.some(z => z !== q && t > z.at - 0.01 && t < z.until)) {
            g.now.p.add(W0.clone().sub(want).applyQuaternion(bq).multiplyScalar(bs.x))
            g.place()
          }
        }
        const part = P[`a${k}`]
        const loose = this.short ? 1 : this.fit === 1 ? 1.06 : 1.2
        const prof = this.short
          ? x => { const b = x < this.sleeve ? 1.2 + 0.1 * (x / this.sleeve) : 1; const r = lerp(0.053, 0.027, smooth(0.05, 1.05, x)) + 0.005 * exp(-(((x - 0.62) / 0.1) ** 2)); return [r * b, r * b] }
          : profile([[0, 0.057 * loose, 0.06 * loose], [0.25, 0.051 * loose, 0.053 * loose], [0.5, 0.045 * loose, 0.047 * loose], [0.72, 0.042 * loose, 0.043 * loose], [0.9, 0.04 * loose, 0.04 * loose], [0.965, 0.0365 * loose, 0.036 * loose], [1, 0.0335, 0.032]])
        const rows = (part.rows ??= Array.from({ length: part.nv }, (_, v) => { const x = (v / (part.nv - 1)) ** (P[`s${k}`] ? 1.25 : 1); return this.short && abs(x - this.sleeve) < 0.018 ? this.sleeve + (x < this.sleeve ? -0.001 : 0.001) : x }))
        const cap = x => P[`s${k}`] ? sqrt(max(0.01, 1 - (max(0, 0.0769 - x) / 0.0906) ** 2)) : (x < 0.1 ? sqrt(max(0.01, 1 - (1 - x / 0.1) ** 2)) : 1)
        const fold = x => (this.short ? 1 : 1 + 0.022 * sin(x * 46 + this.seed) * smooth(0.3, 0.5, x) * smooth(0.95, 0.8, x))
        if (S.bar) [E, turn, fingers] = this.gripBar(S.bar, k, S0, W0)
        const d2 = limb(skin, part, S0, E, W0, 0.085, x => { const [a, b] = prof(x); return [a * cap(x) * fold(x), b * cap(x) * fold(x)] }, rows, 0.045)
        if (!this.short) this.cuff(part, rows, W0, turn, d2)
        if (P[`s${k}`]) this.armhole(k, s, at, free[k].S0, E)
        if (this.short) this.bareWrist(part, rows, W0, turn, d2)
        const mesh = this.hands[i]
        mesh.geometry = handFor(fingers, this.o.skin)
        // Built as a right hand; the left one is its mirror image.
        mesh.userData.bent = Math.acos(clamp(d2.dot(Y.clone().applyQuaternion(turn)), -1, 1)) / DEG
        mesh.matrix.compose(W0.clone().addScaledVector(d2, -0.002), turn, new T.Vector3(k === 'L' ? -1 : 1, 1, 1))
        left = { E, W: W0, y: Y.clone().applyQuaternion(turn), r: this.girth(0.8) }
      })

      // Legs.
      const up0 = new T.Vector3(0, 1, 0).applyQuaternion(q0)
      ;['L', 'R'].forEach((k, i) => {
        const s = i ? -1 : 1
        const f = foot[k], { A, K, C } = legs[k]
        const part = P[`l${k}`]
        // Shorts and socks end in a clean edge: two rings lie right next to each other there.
        const rows = (part.rows ??= Array.from({ length: part.nv }, (_, v) => {
          const x = v / (part.nv - 1), edge = this.o.shorts ? [0.5, 0.9].find(e => abs(x - e) < 0.55 / (part.nv - 1) + 1e-6) : undefined
          return edge === undefined ? x : edge + (x < edge ? -0.001 : 0.001)
        }))
        const prof = this.o.shorts
          ? x => { const b = x < 0.5 ? 1.18 + 0.2 * x : 1; const r = lerp(0.082, 0.037, smooth(0, 0.95, x)) + 0.012 * exp(-(((x - 0.66) / 0.12) ** 2)); return [r * b * w, r * b * w] }
          : profile([[0, 0.086 * w, 0.092 * w], [0.2, 0.082 * w, 0.087 * w], [0.45, 0.066, 0.07], [0.55, 0.062, 0.066], [0.72, 0.06, 0.064], [0.93, 0.0535, 0.0605], [0.975, 0.0545, 0.0665], [1, 0.0515, 0.0645]])
        const fold = x => (this.o.shorts ? 1 : 1 + 0.03 * sin(x * 70 + this.seed) * smooth(0.8, 0.95, x) + 0.014 * sin(x * 60) * exp(-(((x - 0.5) / 0.06) ** 2)))
        const m = this.feet[i]
        // The thigh ends in a round inside the hip, so that no swing of the leg opens it. Bent, it is what somebody sits on.
        const thigh = K.clone().sub(A).normalize(), bent = smooth(0.25, 0.8, 1 + thigh.dot(up0))
        const cap = x => (x < 0.09 ? sqrt(max(0.004, 1 - (1 - x / 0.09) ** 2)) : 1)
        const shoe = new T.Quaternion().setFromEuler(new T.Euler(f.pitch * DEG, s * f.out * DEG, 0, 'YXZ'))
        const d2 = limb(skin, part, A, K, C, 0.1, x => { const [a, b] = prof(x); return [a * fold(x) * cap(x), b * fold(x) * cap(x)] }, rows, lerp(0.055, 0.076, bent))
        const ankle = new T.Quaternion().setFromUnitVectors(d2.clone().negate(), new T.Vector3(0, 1, 0).applyQuaternion(shoe)), far_ = 2 * Math.acos(min(1, abs(ankle.w)))
        // A foot that stands on its toes bends inside the trousers; the cloth goes along only so far.
        if (far_ > 0.6) ankle.copy(new T.Quaternion().slerp(ankle, 0.6 / far_))
        const v3 = new T.Vector3(), back = new T.Vector3(0, 0, this.o.shorts ? 0 : -0.0155).applyQuaternion(shoe)
        rows.forEach((x, v) => {
          const go = smooth(0.84, 0.955, x)
          if (go <= 0) return
          const q = new T.Quaternion().slerp(ankle, go)
          for (let u = 0; u < NU; u++) {
            skin.get(part, v, u, v3).sub(C).applyQuaternion(q).add(C).addScaledVector(back, go)
            skin.set(part, v, u, v3.x, v3.y, v3.z)
          }
        })
        m.position.copy(C)
        m.rotation.order = 'YXZ'
        m.rotation.set(f.pitch * DEG, s * f.out * DEG, 0)
        m.scale.setScalar(1.04)
      })
      if (S.slip) this.feet.forEach((m, i) => m.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(Z, (i ? -1 : 1) * S.slip.out * DEG)))
      skin.finish()
      this.hairFall(at)
      if (this.hood) {
        const h = at(0.965)
        this.hood.position.copy(h.p)
        this.hood.quaternion.copy(h.q).multiply(new T.Quaternion().setFromAxisAngle(X, 0.3))
        const b = at(0.2)
        this.pocket.position.copy(b.p).add(new T.Vector3(0, 0, 0.113 * this.fit * w).applyQuaternion(b.q))
        this.pocket.quaternion.copy(b.q)
      }
      // Talking: the mouth opens on every word.
      for (const k of this.talks) {
        if (t < k.at || t > k.end) continue
        const words = this.st.said.words || []
        const x = words.find(q => t >= q.t - 0.03 && t < q.e + 0.03)
        if (x) S.open = max(S.open, 0.28 + 0.42 * abs(sin((t - x.t) * 14 + x.t)))
      }
      moveFace(this.head, S, t + this.st.global0, this.seed)
      this.body.updateMatrixWorld(true)
      }
    }
    /** The end of a long sleeve: it turns half the way with the hand, and it is closed around the wrist, so nobody looks into it. */
    cuff(part, rows, W0, turn, d) {
      const y = new T.Vector3(0, 1, 0).applyQuaternion(turn), bend = new T.Quaternion().setFromUnitVectors(d, y), v3 = new T.Vector3(), last = part.nv - 1
      rows.forEach((x, v) => {
        const go = smooth(0.84, 1, x)
        if (go <= 0) return
        const q = new T.Quaternion().slerp(bend, go * 0.62)
        // The last ring lies inside the cuff, tight around the wrist.
        const c = v === last ? W0.clone().addScaledVector(d, -0.011) : null
        for (let u = 0; u < NU; u++) {
          this.skin.get(part, v, u, v3)
          if (c) v3.sub(W0).multiplyScalar(0.42).add(c)
          v3.sub(W0).applyQuaternion(q).add(W0)
          this.skin.set(part, v, u, v3.x, v3.y, v3.z)
        }
      })
    }
    /** The bare round of the shoulder, and the hem of the shirt where it comes out of it. */
    armhole(k, s, at, S0, E) {
      const ball = this.p[`s${k}`], hem = this.p[`h${k}`], shirt = this.p.top, { p, q } = at(0.835), r = 0.0523, back = q.clone().invert()
      const c = S0.clone().sub(p).applyQuaternion(back), arm = E.clone().sub(S0).normalize().applyQuaternion(back), v = new T.Vector3(), set = (part, i, u) => (v.applyQuaternion(q).add(p), this.skin.set(part, i, u, v.x, v.y, v.z))
      const on = (o, a) => v.set(c.x + s * r * cos(o), c.y + r * sin(o) * cos(a), c.z + r * sin(o) * sin(a))
      // The side of the shirt as it is now, row by row from the chest to the collar, each from the back to the front.
      const side = [8, 9, 10, 11, 12, 13, 14, 15].map(i => Array.from({ length: 15 }, (_, j) => new T.Vector3().fromArray(this.skin.pos, (shirt.base + i * shirt.nu + ((s > 0 ? 7 - j : 9 + j) + 32) % 32) * 3).sub(p).applyQuaternion(back)))
      const bare = () => {
        let low = null
        for (const row of side) {
          let j = 0
          while (j < 13 && row[j + 1].z < v.z) j++
          const f = clamp((v.z - row[j].z) / (row[j + 1].z - row[j].z)), x = lerp(row[j].x, row[j + 1].x, f) * s, y = lerp(row[j].y, row[j + 1].y, f)
          if (y >= v.y) return !low || v.x * s > lerp(low.x, x, (v.y - low.y) / (y - low.y))
          low = { x, y }
        }
        return true
      }
      for (let i = 0; i < ball.nv; i++) for (let u = 0; u < ball.nu; u++) (on(lerp(0.02, 1.9, i / (ball.nv - 1)), (-s * u / ball.nu) * PI * 2), set(ball, i, u))
      const line = Array.from({ length: hem.nv - 1 }, (_, i) => {
        const a = (i / (hem.nv - 1)) * PI * 2
        let lo = 0, hi = 1.8
        for (let n = 0; n < 14; n++) { const m = (lo + hi) / 2; on(m, a), bare() ? (lo = m) : (hi = m) }
        return lo
      }).map((o, i, all) => on([-2, -1, 0, 1, 2].reduce((x, d) => x + all[(i + d + all.length) % all.length] * [0.4, 0.24, 0.06][abs(d)], 0), (i / all.length) * PI * 2).clone())
      const n = line.length
      for (let i = 0; i < hem.nv; i++) {
        const o = line[i % n], t = line[(i + 1) % n].clone().sub(line[(i + n - 1) % n]).normalize(), out = o.clone().sub(c).normalize(), b = t.clone().cross(out).normalize()
        // Where the arm lies over it, it runs out under the arm.
        const thin = 1 - 0.95 * smooth(-0.022, 0.006, o.clone().sub(c).dot(arm))
        for (let u = 0; u < hem.nu; u++) (v.copy(o).addScaledVector(out, thin * 0.0036 * cos((u / hem.nu) * PI * 2)).addScaledVector(b, thin * 0.006 * sin((u / hem.nu) * PI * 2)), set(hem, i, u))
      }
    }
    /** The end of a bare arm is the beginning of the hand: over the last part it becomes the oval of the wrist, turned with it. */
    bareWrist(part, rows, W0, turn, d2) {
      const y = Y.clone().applyQuaternion(turn), along = new T.Quaternion().setFromUnitVectors(y, d2).multiply(turn), back = along.clone().invert(), P = this.skin.pos, p = new T.Vector3(), c = new T.Vector3(), q = new T.Vector3(), L = UPPER + LOWER + 0.045
      const o = d2.clone().multiplyScalar(-0.002).add(W0)
      for (let v = 0; v < part.nv; v++) {
        const left = (1 - rows[v]) * L, x = smooth(0.13, 0.012, left)
        if (x <= 0) continue
        // Along the arm first, then along the hand, in a soft bend; the last ring lies just inside the palm.
        const h = 0.014 - left, bent = smooth(-0.13, -0.034, h), up = h < 0 ? bent * lerp(0.86, 1, smooth(-0.03, 0, h)) : 1
        c.copy(o).addScaledVector(d2, h * (1 - up)).addScaledVector(y, h * up)
        const u = clamp(h / 0.02), w = h > 0 ? lerp(PALM[1][1], PALM[2][1], u) - 0.0012 * u : lerp(0.0245, 0.0262, smooth(0, -0.06, h)), t = h > 0 ? lerp(PALM[1][2], PALM[2][2], u) - 0.0012 * u : lerp(0.0178, 0.0235, smooth(0, -0.06, h))
        const m = new T.Vector3(), ring = along.clone().slerp(turn, bent)
        for (let i = 0; i < NU; i++) m.add(p.fromArray(P, (part.base + v * NU + i) * 3))
        m.multiplyScalar(1 / NU)
        for (let i = 0; i < NU; i++) {
          const k = (part.base + v * NU + i) * 3
          p.fromArray(P, k)
          q.copy(p).sub(m).applyQuaternion(back)
          const a = atan2(q.z / t, q.x / w), e = 2 / 2.8
          q.set(w * Math.sign(cos(a)) * abs(cos(a)) ** e, 0, t * Math.sign(sin(a)) * abs(sin(a)) ** e).applyQuaternion(ring).add(c)
          p.lerp(q, x).toArray(P, k)
        }
      }
    }
    /** Long hair hangs down whatever the head does, and lies on the shoulders and the hood, not in them. */
    hairFall(at) {
      const F = this.head.userData.fall
      if (!F) return
      const { skin, rest, rows, nu, nv, up, y0 } = F, part = skin.parts[0], hs = this.head.scale.x
      const hq = this.head.quaternion, hp = this.head.position, back = hq.clone().invert()
      const G = new T.Vector3(0, -1, 0).applyQuaternion(this.frame.q.clone().invert()), d0 = new T.Vector3(0, -1, 0).applyQuaternion(hq)
      const hang = new T.Quaternion().setFromUnitVectors(d0, G), I = new T.Quaternion(), loose = 0.85 * smooth(0.4, 0.9, -G.y)
      const top = at(1), tq = top.q.clone().invert(), c = hp.clone().addScaledVector(d0, -y0 * hs), d = new T.Vector3()
      const qs = [], cs = []
      for (let k = up + 1; k < nv; k++) {
        const y = rows[k], q = I.clone().slerp(hang, loose * smooth(0, 0.1, y0 - y))
        c.addScaledVector(d.copy(d0).applyQuaternion(q), ((k > up + 1 ? rows[k - 1] : y0) - y) * hs)
        qs.push(q.multiply(hq))
        cs.push(c.clone())
      }
      const neck = new T.Line3(new T.Vector3(0, -0.045, 0), new T.Vector3(0, -0.056, -0.012).applyQuaternion(hq).add(hp).sub(top.p).applyQuaternion(tq))
      // How far out the shoulders come at a depth below the collar, seen from its middle.
      const wide = (y, sx, sz) => { const [a, b, drop] = SHOULDERS(y - 0.004); return ((sx / a) ** 2.35 + (sz / b) ** 2.35) ** (-1 / 2.35) - drop * sx ** 1.6 }
      const line = Array.from({ length: nv - up - 1 }, () => new T.Vector3()), n = line.length, gy = G.clone().negate()
      for (let u = 0; u < nu; u++) {
        line.forEach((v, j) => {
          const [x, h, z] = rest[u * nv + up + 1 + j]
          v.set(x, h - rows[up + 1 + j], z).multiplyScalar(hs).applyQuaternion(qs[j]).add(cs[j]).sub(top.p).applyQuaternion(tq)
        })
        // A strand that would end inside a shoulder gives way to the outside a little and is laid down on it for the rest.
        const e = line[n - 1], r = hypot(e.x, e.z) || 1e-4, sx = abs(e.x / r), sz = abs(e.z / r), more = clamp(wide(-e.y, sx, sz) + 0.012 - r, 0, 0.022)
        let low = -0.01
        let w1 = wide(low, sx, sz)
        while (low < 0.24) {
          const w2 = wide(low + 0.008, sx, sz), need = r + more - 0.004
          if (w2 >= need) { low += 0.008 * clamp((need - w1) / (w2 - w1 || 1)); break }
          w1 = w2
          low += 0.008
        }
        // Behind the neck it ends in the hood.
        if (this.hood && e.z < 0) low = min(low, lerp(0.24, 0.056, smooth(0.35, 0.6, sz)))
        const way = line[0].clone().sub(neck.closestPointToPoint(line[0], true, new T.Vector3())).normalize()
        const y1 = line[0].y, k = low >= 0.24 ? 1 : clamp((y1 + low + lerp(0.03, -0.006, smooth(0.06, 0.1, r))) / (y1 - e.y), 0.45, 1)
        line.forEach((v, j) => {
          const m = 1 + (more / r) * smooth(0.25, 1, j / (n - 1))
          v.set(v.x * m, y1 + (v.y - y1) * lerp(1, k, smooth(0, 0.4, j / (n - 1))), v.z * m)
          // And past the neck, on its own side.
          const off = v.clone().sub(neck.closestPointToPoint(v, true, new T.Vector3())), room = 0.068 + 0.007 * rest[u * nv + up + 1 + j][3], along = off.dot(way), over2 = room * room - off.lengthSq() + along * along
          if (over2 > 0 && along < sqrt(over2)) v.addScaledVector(way, (sqrt(over2) - along) * smooth(0, 0.14, j / (n - 1)))
          v.applyQuaternion(top.q).add(top.p)
          // On a pillow or on the floor it is spread out on top.
          if (this.under !== null) v.addScaledVector(G, -max(0, this.under + 0.007 - 0.005 * rest[u * nv + up + 1 + j][3] - v.dot(gy) - this.body.matrix.elements[13]) * smooth(0, 0.3, j / (n - 1)))
          v.sub(hp).applyQuaternion(back).multiplyScalar(1 / hs)
          // Never into the back of the head.
          const g = 0.003 + 0.003 * rest[u * nv + up + 1 + j][3] + 0.007 * smooth(0, 4, j), round = sqrt(max(0, 1 - (v.y / (0.112 + g)) ** 2)) / (hypot(v.x / (0.086 + g), v.z / (0.0945 + g)) || 1)
          if (round > 1 && v.z < 0 && (u < nu / 2 || j > 3)) (v.x *= round), (v.z *= round)
          skin.set(part, up + 1 + j, u, v.x, v.y, v.z)
        })
      }
      skin.finish()
    }
    /** Wrist and turn of a hand that is on a thing, in the measure of the body. */
    handAs(good, k, f, S0, P) {
      const { q: bq, s } = this.frame, back = bq.clone().invert()
      let X = f.X.clone().applyQuaternion(P.q).applyQuaternion(back), y = f.y.clone().applyQuaternion(P.q).applyQuaternion(back), z = f.z.clone().applyQuaternion(P.q).applyQuaternion(back)
      const w = this.body.worldToLocal(f.o.clone().applyQuaternion(P.q).add(P.p))
      if (f.free) {
        // A handle turns in the fist: the hand goes on where the arm points.
        const c = this.body.worldToLocal(f.at.clone().multiplyScalar(good.how.s).applyQuaternion(P.q).add(P.p))
        const d = c.clone().sub(S0).normalize()
        for (let n = 0; n < 2; n++) d.copy(this.frame.forearm(k.s, this.body.localToWorld(c.clone().addScaledVector(d, -0.08))).applyQuaternion(back))
        d.add(new T.Vector3(0, -0.08, 0))
        y = d.addScaledVector(X, -d.dot(X)).normalize()
        z = k.s === 'L' ? y.clone().cross(X) : X.clone().cross(y)
        w.copy(c).addScaledVector(X, -f.hook.x).addScaledVector(y, -f.hook.y).addScaledVector(z, -f.hook.z)
      }
      return { w, y, z, q: quat(y.clone().cross(z), y, z) }
    }
    /** A point that is not inside the own legs: pushed out to where it is nearest, and from the middle to where `bias` points. */
    outOfLegs(P, r, bias) {
      for (const k of ['L', 'R']) for (const [a, b] of [[this.legs[k].A, this.legs[k].K], [this.legs[k].K, this.legs[k].C]]) {
        const d = b.clone().sub(a), l2 = d.lengthSq() || 1, u = clamp(P.clone().sub(a).dot(d) / l2), v = P.clone().sub(a).addScaledVector(d, -u), R = r + 0.082, l = v.length()
        if (l >= R) continue
        const n = v.clone().multiplyScalar(1 / (l || 1)).multiplyScalar(l / R).addScaledVector(bias, 1 - l / R)
        n.addScaledVector(d, -n.dot(d) / l2).normalize()
        const h = v.dot(n)
        P.addScaledVector(n, -h + sqrt(max(0, h * h + R * R - l * l)))
      }
      return P
    }
    /** How far a hand is on its way back from the reading grip to the one it puts the thing down or hands it over with. */
    undone(k, t) {
      const at = k.back ? (k.down ? k.down.at - k.down.dur : k.gave ? k.gave.at : 1e9) : 1e9
      return smooth(at - 0.12, at + 0.42, t)
    }
    /** The same, while the hand changes its grip on the way up. */
    handOn(good, k, S0, P, t) {
      const a = this.handAs(good, k, k.f, S0, P), late = k.back && k.way !== 'hold' ? 0.26 : 0, x = k.f2 ? smooth(k.at + 0.22 + late, k.at + 0.72 + late, t) * (1 - this.undone(k, t)) : 0
      if (x <= 0) return a
      const b = this.handAs(good, k, k.f2, S0, P)
      if (x >= 1) return b
      const q = a.q.clone().slerp(b.q, x)
      return { w: a.w.lerp(b.w, x), q, y: new T.Vector3(0, 1, 0).applyQuaternion(q), z: new T.Vector3(0, 0, 1).applyQuaternion(q) }
    }
  }
  /** How close the straight way from a to b comes to a point, seen from above. */
  function nearest(a, b, p) {
    const x = b.x - a.x, z = b.z - a.z, u = clamp(((p.x - a.x) * x + (p.z - a.z) * z) / (x * x + z * z || 1))
    return hypot(a.x + x * u - p.x, a.z + z * u - p.z)
  }
  function turnTo(a, b, x) {
    let d = (b - a) % (PI * 2)
    if (d > PI) d -= PI * 2
    if (d < -PI) d += PI * 2
    return a + d * x
  }
  function closeRing(geo, rings, n) {
    const idx = [...geo.index.array]
    for (let j = 0; j < n; j++) {
      const a = (rings - 1) * n + j, b = (rings - 1) * n + ((j + 1) % n)
      idx.push(a, b, (j + 1) % n, a, (j + 1) % n, j)
    }
    geo.setIndex(idx)
    geo.computeVertexNormals()
    return geo
  }
  Stage.prototype.person = function (o = {}) {
    const p = new Person(this, o)
    this.place(p, { at: o.at, turn: o.turn ?? o.face_ ?? 0, in: o.in })
    p.scale.setScalar(((o.height ?? 1.74) / 1.72) * (o.size ?? 1))
    p.atWheel(o.pose, 0, 0)
    // Who lies down at the spot of a bed lies on it, also when nobody said how high it is.
    if ((POSES[o.pose] ?? BASE).lay && !o.in) for (const bed of this.beds ?? []) {
      const v = bed.worldToLocal(p.getWorldPosition(new T.Vector3()))
      if (abs(v.x) < 0.9 && abs(v.z) < 1.1 && v.y < bed.top - 0.05) p.position.y += (bed.top - v.y) * bed.scale.y
    }
    p.dressUp()
    return p
  }

  // ---------------------------------------------------------------- ground, weather, light you can see
  const S_ = Stage.prototype
  /** The ground everywhere: 'asphalt', 'wet', 'concrete', 'planks', 'tiles', 'grass', 'plain', 'polished'. */
  S_.floor = function (type = 'asphalt', o = {}) {
    if (typeof type === 'object') (o = type), (type = o.type ?? 'asphalt')
    if (this.ground) this.scene.remove(this.ground)
    const pat = { wet: 'asphalt', polished: 'plain', snow: 'plain' }[type] ?? type
    const color = o.color ?? { asphalt: '#2a2d34', wet: '#23262d', concrete: '#5b5e64', planks: '#7a5236', tiles: '#7f8388', grass: '#3c5a33', plain: 'ground', polished: '#23262e', snow: '#cfd6e2', carpet: 'second', path: '#3a3e47' }[type]
    const mirror = o.mirror ?? { wet: 1, polished: 1, tiles: 0.5, planks: 0.5 }[type] ?? 0
    // Anything laid flat on the ground wins from it, so two surfaces at the same height never flicker.
    const m = groundMat(pat, { under: 3, color2: type === 'path' ? '#b9b19c' : undefined, ...o, color, mirror, rough: o.rough ?? { polished: 0.16, snow: 0.9 }[type] })
    if (type === 'polished') m.userData.own.uPar.value.y = 0.2
    const g = new T.Mesh(new T.CircleGeometry(420, 64).rotateX(-PI / 2), m)
    g.receiveShadow = true
    g.position.y = o.y ?? 0
    this.ground = g
    this.mirrors = [g]
    this.mirror = mirror > 0
    this.scene.add(g)
    return g
  }
  /** Light you can see in the air. From a lamp, or from "at" to "to". */
  S_.beam = function (o = {}) {
    const lamp = o.lamp
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      uniforms: { ...U, uC: { value: new T.Color() }, uK: { value: 1 }, uLen: { value: 1 } },
      vertexShader: 'varying vec3 vN, vV, vW2; varying float vL; void main(){ vec4 w = modelMatrix*vec4(position,1.); vW2=w.xyz; vL = position.y; vec4 v = viewMatrix*w; vV = -v.xyz; vN = normalMatrix*normal; gl_Position = projectionMatrix*v; }',
      fragmentShader: `varying vec3 vN, vV, vW2; varying float vL; uniform vec3 uC; uniform float uK; ${NOISE} uniform float uTime;
        void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float a = pow(f, 2.2)*pow(1.-vL, 1.5)*smoothstep(0.,.03,vL);
          float n = .75+.5*fbm(vec3(vW2.x*1.1, vW2.y*.8-uTime*.12, vW2.z*1.1)); a *= n*smoothstep(0., .8, length(vV)); gl_FragColor = vec4(uC*uK*a, 1.); }`,
    })
    // y runs from 0 at the lamp to 1 at the end.
    const cone = new T.Mesh(new T.CylinderGeometry(1, 0.03, 1, 48, 16, true).translate(0, 0.5, 0), m)
    const holder = new T.Group()
    holder.add(cone)
    let strength = 0
    // From inside the cone it would only be a yellow fog over the whole picture.
    const inside = new T.Vector3()
    cone.onBeforeRender = (r, s, cam) => {
      cone.worldToLocal(inside.setFromMatrixPosition(cam.matrixWorld))
      const y = inside.y
      const deep = y > -0.05 && y < 1.1 ? smooth(1.5, 0.75, hypot(inside.x, inside.z) / max(0.03, y)) : 0
      m.uniforms.uK.value = strength * (1 - 0.9 * deep)
      m.uniformsNeedUpdate = true
    }
    ;(lamp || this.scene).add(holder)
    const power = o.power ?? 0.35
    this.tick(() => {
      let a, b, spread, k, c
      if (lamp) {
        a = new T.Vector3()
        b = lamp.to.clone().sub(lamp.position)
        spread = holder.spread ?? Math.tan(lamp.angle * 0.82)
        k = lamp.power
        c = lamp.color
      } else {
        a = vec(o.at ?? [0, 4, 0])
        b = vec(o.to ?? [0, 0, 0]).sub(a)
        spread = o.spread ?? 0.35
        k = o.on ?? 1
        c = col(o.color ?? '#ffd3a1')
      }
      const l = b.length()
      holder.position.copy(a)
      holder.quaternion.setFromUnitVectors(Y, b.normalize())
      holder.scale.set(l * spread, l, l * spread)
      holder.visible = k > 0.002
      m.uniforms.uC.value.copy(c)
      strength = power * k * (holder.less ?? 1)
    })
    return holder
  }
  /** Rain, snow, dust or leaves in a box around a spot. amount 0 to 1 can change over time with w.to(). */
  S_.weather = function (kind = 'rain', o = {}) {
    const area = o.area ?? { rain: 16, snow: 14, dust: 7, leaves: 10, sparks: 5 }[kind] ?? 12
    const top = o.top ?? { rain: 9, snow: 8, dust: 4.5, leaves: 6, sparks: 4 }[kind] ?? 6
    const n = o.count ?? { rain: 2600, snow: 1500, dust: 420, leaves: 90, sparks: 160 }[kind] ?? 600
    const r = Kit.random(o.seed ?? 11)
    const g = new T.InstancedBufferGeometry()
    const quad = new T.PlaneGeometry(1, 1)
    g.index = quad.index
    g.setAttribute('position', quad.attributes.position)
    g.setAttribute('uv', quad.attributes.uv)
    const A = new Float32Array(n * 4), B = new Float32Array(n * 4)
    for (let k = 0; k < n; k++) {
      A.set([(r() - 0.5) * area, r() * top, (r() - 0.5) * area, r()], k * 4)
      B.set([r(), r(), r(), r()], k * 4)
    }
    g.setAttribute('a', new T.InstancedBufferAttribute(A, 4))
    g.setAttribute('b', new T.InstancedBufferAttribute(B, 4))
    g.instanceCount = n
    const K = { rain: 0, snow: 1, dust: 2, leaves: 3, sparks: 4 }[kind] ?? 1
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide,
      blending: K === 3 ? T.NormalBlending : T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      uniforms: { uTime: U.uTime, uHor: U.uHor, uTop: { value: top }, uK: { value: K }, uAmt: { value: 1 }, uC: { value: col(o.color ?? { rain: '#b9cbe6', snow: '#e8eefb', dust: '#ffd9a8', leaves: 'accent', sparks: 'accent' }[kind]) }, uP: { value: o.power ?? 1 }, uLampP: { value: new T.Vector3(0, 3, 0) }, uLampC: { value: new T.Color(0, 0, 0) } },
      vertexShader: `attribute vec4 a, b; uniform float uTime, uTop, uK, uAmt; varying vec2 vUv; varying float vA; varying vec3 vP;
        void main(){ vUv=uv; vec3 p=a.xyz; float t=uTime; vA=step(b.w,uAmt)*(.45+.55*b.x); vec3 up=vec3(0.,1.,0.); vec2 s;
          if(uK<.5){ p.y=mod(p.y-t*(8.5+b.x*2.5),uTop); p.x+=p.y*.05; up=normalize(vec3(.05,1.,0.)); s=vec2(.0055,.34+.2*b.y); }
          else if(uK<1.5){ p.y=mod(p.y-t*(.55+b.x*.5),uTop); p.x+=sin(t*(.5+b.y)+b.z*6.)*.35; p.z+=cos(t*(.4+b.x)+b.y*6.)*.3; s=vec2(.02+.022*b.z); }
          else if(uK<2.5){ p.y=mod(p.y+t*(.03+.05*(b.x-.5)),uTop); p.x+=sin(t*(.16+b.y*.2)+b.z*6.)*.4; p.z+=cos(t*(.13+b.x*.2)+b.y*6.)*.4; s=vec2(.006+.010*b.z*b.z); vA*=.35+.65*sin(t*(.6+b.y)+b.x*6.)*.5+.3; }
          else if(uK<3.5){ p.y=mod(p.y-t*(.5+b.x*.4),uTop); p.x+=sin(t*(1.1+b.y)+b.z*6.)*.6; s=vec2(.05+.03*b.z)*vec2(1.,abs(sin(t*2.*b.x+b.y*6.))*.8+.2); }
          else { p.y=mod(p.y+t*(.7+b.x*1.2),uTop); p.x+=sin(t*(1.6+b.y*2.)+b.z*6.)*.25; s=vec2(.007+.008*b.z); vA*=1.-p.y/uTop; }
          vec4 w=modelMatrix*vec4(p,1.); vP=w.xyz; vec3 v=cameraPosition-w.xyz; vec3 rt; if(uK<.5){ rt=normalize(cross(up,v)); w.xyz+=rt*position.x*s.x*(1.+length(v)*.05)+up*position.y*s.y; }
          else { rt=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); vec3 u2=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); w.xyz+=(rt*position.x*s.x+u2*position.y*s.y)*2.; }
          float d=length(v); vA*=uK<.5 ? smoothstep(1.4,3.4,d) : smoothstep(.5,1.6,d); gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `varying vec2 vUv; varying float vA; varying vec3 vP; uniform vec3 uC,uHor,uLampP,uLampC; uniform float uK,uP;
        void main(){ vec2 q=vUv*2.-1.; float e = uK<.5 ? (1.-q.x*q.x)*smoothstep(1.,.2,abs(q.y)) : smoothstep(1.,uK>2.5&&uK<3.5 ? .9 : .1,length(q));
          vec3 lit = uLampC/(1.+dot(vP-uLampP,vP-uLampP)*.35);
          vec3 c = uK<.5 ? uC*(uHor*.55+.028+lit*1.5) : uK<1.5 ? uC*(uHor*.9+.10+lit*1.6) : uK<2.5 ? uC*(uHor*.4+.05+lit*2.) : uK<3.5 ? uC*.35 : uC*3.2;
          if(uK>2.5&&uK<3.5) gl_FragColor=vec4(c,e*vA); else gl_FragColor=vec4(c*e*vA*uP,1.); }`,
    })
    const mesh = new T.Mesh(g, m)
    mesh.frustumCulled = false
    mesh.renderOrder = 5
    const grp = this.place(new T.Group(), { at: o.at ?? [0, 0, 0] })
    grp.add(mesh)
    grp.amount = o.amount ?? 1
    this.tick(() => {
      m.uniforms.uAmt.value = grp.amount
      mesh.visible = grp.amount > 0.001
      // Drops shine near the strongest lamp.
      const l = this.lamps.filter(x => x.power > 0).sort((a, b) => b.power - a.power)[0]
      if (l) {
        l.getWorldPosition(m.uniforms.uLampP.value)
        if (l.to) m.uniforms.uLampP.value.lerp(l.to, 0.3)
        m.uniforms.uLampC.value.copy(l.color).multiplyScalar(l.power * 0.5)
      } else m.uniforms.uLampC.value.setRGB(0, 0, 0)
    })
    if (kind === 'rain' && o.splash !== false) this.splashes(grp, area, r)
    return grp
  }
  S_.splashes = function (grp, area, r) {
    const n = 420
    const g = new T.InstancedBufferGeometry()
    const quad = new T.PlaneGeometry(1, 1).rotateX(-PI / 2)
    g.index = quad.index
    g.setAttribute('position', quad.attributes.position)
    g.setAttribute('uv', quad.attributes.uv)
    const A = new Float32Array(n * 4)
    for (let k = 0; k < n; k++) A.set([(r() - 0.5) * area * 0.8, r(), (r() - 0.5) * area * 0.8, r()], k * 4)
    g.setAttribute('a', new T.InstancedBufferAttribute(A, 4))
    g.instanceCount = n
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      uniforms: { uTime: U.uTime, uHor: U.uHor, uAmt: { value: 1 } },
      vertexShader: 'attribute vec4 a; uniform float uTime, uAmt; varying vec2 vUv; varying float vF; void main(){ vUv=uv; float c=uTime*(1.6+a.w)+a.y*9.; vF=fract(c); float id=floor(c); vec3 p=vec3(a.x+sin(id*12.9+a.w*70.)*.9,.012,a.z+cos(id*7.3+a.y*50.)*.9); p+=position*(.03+vF*.16); vF=(1.-vF)*step(a.w,uAmt); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(p,1.); }',
      fragmentShader: 'varying vec2 vUv; varying float vF; uniform vec3 uHor; void main(){ float d=length(vUv*2.-1.); float e=smoothstep(.12,.0,abs(d-.82)); gl_FragColor=vec4((uHor*.8+.05)*e*vF*vF,1.); }',
    })
    const mesh = new T.Mesh(g, m)
    mesh.frustumCulled = false
    grp.add(mesh)
    this.tick(() => {
      m.uniforms.uAmt.value = grp.amount
      mesh.visible = grp.amount > 0.01
    })
  }

  // ---------------------------------------------------------------- things and places
  const pane = (a, b, c, d) => {
    const p = [a, b, c, d]
    const n = new T.Vector3().crossVectors(vec(b).sub(vec(a)), vec(d).sub(vec(a))).normalize()
    return raw(p.flat(), p.flatMap(() => [n.x, n.y, n.z]), [0, 1, 2, 0, 2, 3])
  }
  const glassMesh = geo => {
    const m = new T.Mesh(geo, mats().glass)
    m.renderOrder = 3
    return m
  }
  const shine = (geo, color, power, o) => {
    const m = new T.Mesh(geo, glowMat(color, power, o))
    m.set = k => m.material.color.copy(m.material.userData.base).multiplyScalar(max(0, k))
    return m
  }
  const solid = (geo, mat) => {
    const m = new T.Mesh(geo, mat)
    m.castShadow = m.receiveShadow = true
    return m
  }
  /** Something from the Kit.model kit that sits in its own group with the usual at, turn, size. */
  S_.thing = function (model, o) {
    const g = this.group(o)
    if (model) g.add(model instanceof Model ? model.mesh() : model)
    return g
  }

  // A picture drawn by hand on a screen or a sign. draw(ctx, w, h, t)
  function canvasPane(st, w, h, px, draw, power, live) {
    const c = document.createElement('canvas')
    c.width = px
    c.height = Math.round((px * h) / w)
    const ctx = c.getContext('2d')
    const tex = new T.CanvasTexture(c)
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = 8
    const m = shine(new T.PlaneGeometry(w, h), '#ffffff', power, { map: tex, clear: true })
    let done = null
    const paint = t => {
      const key = live ? Math.round(t * FPS) : 0
      if (key === done) return
      done = key
      ctx.save()
      ctx.clearRect(0, 0, c.width, c.height)
      draw(ctx, c.width, c.height, t)
      ctx.restore()
      tex.needsUpdate = true
    }
    if (document.fonts?.load) document.fonts.load('700 60px "Montserrat"').then(() => (done = null)).catch(() => {})
    st.tick(paint)
    return m
  }
  /** A still picture made of light: what is behind a window. */
  function paintGeo(geo, w, h, draw, power) {
    const c = document.createElement('canvas')
    c.width = w
    c.height = h
    draw(c.getContext('2d'), w, h)
    const tex = new T.CanvasTexture(c)
    tex.colorSpace = T.SRGBColorSpace
    return shine(geo, '#ffffff', power, { map: tex })
  }
  const css = c => `#${c.getHexString()}`
  /** The outside seen from a room: evening sky with far windows, or a bright sky. */
  const outside = (color, seed, day) => (x, w, h) => {
    const g = x.createLinearGradient(0, 0, 0, h)
    const c = col(color)
    g.addColorStop(0, css(c.clone().multiplyScalar(day ? 0.75 : 0.16)))
    g.addColorStop(0.75, css(c.clone().multiplyScalar(day ? 1.1 : 0.5)))
    g.addColorStop(1, css(c.clone().multiplyScalar(day ? 1.2 : 0.62)))
    x.fillStyle = g
    x.fillRect(0, 0, w, h)
    const r = Kit.random(seed)
    for (let k = 0; k < 9; k++) {
      const bw = w * (0.1 + r() * 0.13), bh = h * (0.2 + r() * 0.36), bx = r() * w - bw / 2
      x.fillStyle = css(c.clone().multiplyScalar(day ? 0.55 + r() * 0.15 : 0.1 + r() * 0.06))
      x.fillRect(bx, h - bh, bw, bh)
      x.fillStyle = css(col('accent').lerp(new T.Color('#ffd9a0'), 0.5))
      if (!day) for (let q = 0; q < 14; q++) if (r() > 0.6) x.fillRect(bx + bw * (0.14 + 0.3 * (q % 3)), h - bh + 10 + 19 * floor(q / 3), bw * 0.15, 9)
    }
  }
  /** A lit room seen through glass: lamps under the ceiling, warm wall, dark shapes. */
  const indoors = (color, seed) => (x, w, h) => {
    const c = col(color)
    const g = x.createLinearGradient(0, 0, 0, h)
    g.addColorStop(0, css(c.clone().multiplyScalar(0.5)))
    g.addColorStop(0.35, css(c.clone().multiplyScalar(0.8)))
    g.addColorStop(1, css(c.clone().multiplyScalar(0.2)))
    x.fillStyle = g
    x.fillRect(0, 0, w, h)
    const r = Kit.random(seed)
    x.filter = 'blur(5px)'
    for (let k = 0; k < 9; k++) {
      x.fillStyle = css(c.clone().multiplyScalar(0.1 + r() * 0.16))
      const bw = w * (0.03 + r() * 0.07), bh = h * (0.25 + r() * 0.35)
      x.fillRect(r() * w, h - bh, bw, bh)
    }
    x.filter = 'blur(3px)'
    for (let k = 0; k < 8; k++) {
      const px = w * ((k + 0.5) / 8), q = x.createRadialGradient(px, h * 0.2, 2, px, h * 0.3, h * 0.55)
      q.addColorStop(0, 'rgba(255,236,200,.75)')
      q.addColorStop(1, 'rgba(255,220,160,0)')
      x.fillStyle = q
      x.fillRect(px - h, 0, h * 2, h)
      x.fillStyle = '#fff3da'
      x.fillRect(px - w * 0.012, h * 0.14, w * 0.024, h * 0.045)
    }
  }
  const FONT = '"Montserrat", "Helvetica Neue", sans-serif'
  const roundRect = (x, a, b, w, h, r) => {
    x.beginPath()
    x.roundRect(a, b, w, h, r)
    x.fill()
  }
  /** What a phone or laptop can show. */
  const SCREENS = {
    off() {},
    lock(x, w, h, t, o) {
      x.fillStyle = `#${mix('ground', 'second', 0.35).getHexString()}`
      x.fillRect(0, 0, w, h)
      x.fillStyle = '#fff'
      x.textAlign = 'center'
      x.font = `600 ${w * 0.27}px ${FONT}`
      x.fillText(o.text ?? '9:41', w / 2, h * 0.27)
      for (let k = 0; k < (o.count ?? 2); k++) {
        x.fillStyle = 'rgba(255,255,255,.22)'
        roundRect(x, w * 0.07, h * (0.42 + k * 0.125), w * 0.86, h * 0.105, w * 0.06)
        x.fillStyle = pal.accent
        roundRect(x, w * 0.12, h * (0.445 + k * 0.125), h * 0.055, h * 0.055, w * 0.025)
        x.fillStyle = 'rgba(255,255,255,.75)'
        roundRect(x, w * 0.32, h * (0.452 + k * 0.125), w * 0.42, h * 0.014, 9)
        x.fillStyle = 'rgba(255,255,255,.42)'
        roundRect(x, w * 0.32, h * (0.477 + k * 0.125), w * 0.54, h * 0.014, 9)
      }
    },
    chat(x, w, h, t, o) {
      x.fillStyle = '#12151c'
      x.fillRect(0, 0, w, h)
      const rows = o.rows ?? [[0, 0.6], [1, 0.45], [0, 0.7], [1, 0.62]]
      const shownRows = o.shown ?? rows.length
      rows.slice(0, shownRows).forEach(([mine, l], k) => {
        x.fillStyle = mine ? pal.accent : '#2c323e'
        roundRect(x, mine ? w * (0.94 - l) : w * 0.06, h * (0.14 + k * 0.14), w * l, h * 0.1, w * 0.08)
        x.fillStyle = mine ? 'rgba(0,0,0,.35)' : 'rgba(255,255,255,.4)'
        roundRect(x, (mine ? w * (0.94 - l) : w * 0.06) + w * 0.06, h * (0.168 + k * 0.14), w * (l - 0.16), h * 0.014, 9)
        roundRect(x, (mine ? w * (0.94 - l) : w * 0.06) + w * 0.06, h * (0.196 + k * 0.14), w * (l - 0.26), h * 0.014, 9)
      })
    },
    feed(x, w, h, t) {
      x.fillStyle = '#0f1218'
      x.fillRect(0, 0, w, h)
      const s = (t * 0.55 + 0.25 * sin(t * 2.4)) % 1000
      const r = [pal.accent, pal.second, '#b8574c', '#5c8f6b', '#d9b36a', '#7a6fae']
      for (let k = -1; k < 4; k++) {
        const i = floor(s) + k
        const y = (k - (s % 1)) * h * 0.46 + h * 0.06
        x.fillStyle = r[((i % 6) + 6) % 6]
        roundRect(x, w * 0.05, y, w * 0.9, h * 0.33, w * 0.05)
        x.fillStyle = 'rgba(255,255,255,.35)'
        x.beginPath()
        x.arc(w * (0.35 + 0.3 * (((i * 7) % 5) / 5)), y + h * 0.15, w * 0.13, 0, 7)
        x.fill()
        x.fillStyle = 'rgba(255,255,255,.5)'
        roundRect(x, w * 0.05, y + h * 0.35, w * 0.5, h * 0.018, 9)
        x.fillStyle = 'rgba(255,255,255,.25)'
        roundRect(x, w * 0.05, y + h * 0.38, w * 0.72, h * 0.018, 9)
      }
    },
    call(x, w, h) {
      x.fillStyle = '#141a22'
      x.fillRect(0, 0, w, h)
      x.fillStyle = pal.second
      x.beginPath()
      x.arc(w / 2, h * 0.32, w * 0.2, 0, 7)
      x.fill()
      x.fillStyle = 'rgba(255,255,255,.7)'
      roundRect(x, w * 0.28, h * 0.5, w * 0.44, h * 0.02, 9)
      for (const [c, p] of [['#d2493c', 0.27], ['#49a45f', 0.73]]) {
        x.fillStyle = c
        x.beginPath()
        x.arc(w * p, h * 0.82, w * 0.11, 0, 7)
        x.fill()
      }
    },
    work(x, w, h, t) {
      x.fillStyle = '#10141c'
      x.fillRect(0, 0, w, h)
      const r = Kit.random(4)
      for (let k = 0; k < 13; k++) {
        const l = 0.15 + r() * 0.55, i = floor(r() * 3) * 0.05
        x.fillStyle = [pal.accent, pal.second, '#8e96a6'][floor(r() * 3)]
        x.globalAlpha = k < 3 + t * 2.2 ? 0.85 : 0.12
        roundRect(x, w * (0.07 + i), h * (0.1 + k * 0.064), w * l, h * 0.024, 6)
      }
    },
  }

  let photos = 0
  /** The person's own picture as a big print. h is its height in metres; the width follows the picture. */
  S_.photo = function (file, o = {}) {
    const g = this.group(o)
    const h = o.h ?? 1.2
    const card = new Model({ color: 'white', mat: 'paper' }).box(1, 1, 0.012, { r: 0.004 }).mesh()
    const tex = new T.Texture()
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = 8
    const face = new T.Mesh(new T.PlaneGeometry(1, 1), dress(new T.MeshStandardMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.4, roughness: 0.55 }), { surf: false, key: 'photo' }))
    face.receiveShadow = true
    face.position.z = 0.0075
    g.add(card, face)
    const fit = ratio => {
      face.scale.set(h * ratio, h, 1)
      card.scale.set(h * ratio + h * 0.07, h * 1.07, 1)
    }
    fit(0.75)
    const img = new Image()
    // The first frame waits until the picture is there.
    const hf = (window.__hf ??= {})
    ;(hf.buildReady ??= {})[`photo${photos++}`] = new Promise(done => {
      img.onload = () => {
        tex.image = img
        tex.needsUpdate = true
        fit(img.naturalWidth / img.naturalHeight)
        done()
      }
      img.onerror = () => done()
    })
    img.src = file
    return g
  }
  S_.phone = function (o = {}) {
    const W0 = 0.074, H0 = 0.156
    const g = Object.assign(this.group(o), { isPhone: true })
    const m = new Model({ color: o.color ?? '#23262d', mat: 'metal' })
    m.slab([[-W0 / 2, -H0 / 2], [W0 / 2, -H0 / 2], [W0 / 2, H0 / 2], [-W0 / 2, H0 / 2]], 0.0085, { round: 0.0135, bevel: 0.0022 })
    m.slab([[-0.031, 0.034], [-0.004, 0.034], [-0.004, 0.066], [-0.031, 0.066]], 0.003, { round: 0.007, bevel: 0.001, at: [0, 0, -0.0052], color: '#1a1c22' })
    for (const y of [0.057, 0.043]) m.cyl(0.0052, 0.002, { at: [-0.0175, y, -0.0072], rot: [90, 0, 0], color: '#0a0b0e', mat: 'gloss' })
    g.add(m.mesh())
    const kind = o.screen ?? 'lock'
    const draw = typeof kind === 'function' ? kind : (x, w, h, t) => (SCREENS[g.show] || SCREENS.lock)(x, w, h, t, g.view || o)
    const s = canvasPane(this, W0 - 0.005, H0 - 0.005, 540, (x, w, h, t) => {
      x.beginPath()
      x.roundRect(0, 0, w, h, w * 0.16)
      x.clip()
      x.fillStyle = '#050608'
      x.fillRect(0, 0, w, h)
      draw(x, w, h, t)
    }, 1.1, true)
    s.position.z = 0.00445
    g.add(s)
    g.show = typeof kind === 'function' ? 'own' : kind
    g.glow = o.glow ?? (kind === 'off' ? 0 : 1)
    const l = this.lamp({ at: [0, 0, 0.16], color: o.light ?? '#bcd2ff', power: 0, reach: 1.6, in: g })
    this.tick(() => {
      s.set(min(1.45, 1.25 * g.glow))
      l.power = 0.045 * g.glow * g.scale.x * (o.spill ?? 1)
    })
    return g
  }
  S_.laptop = function (o = {}) {
    const g = this.group(o)
    const c = o.color ?? '#aeb3bb'
    const base = new Model({ color: c, mat: 'metal' }).slab([[-0.16, -0.11], [0.16, -0.11], [0.16, 0.11], [-0.16, 0.11]], 0.012, { round: 0.012, bevel: 0.003, rot: [-90, 0, 0], at: [0, 0.006, 0] })
    base.slab([[-0.135, -0.04], [0.135, -0.04], [0.135, 0.055], [-0.135, 0.055]], 0.002, { round: 0.005, bevel: 0.0005, rot: [-90, 0, 0], at: [0, 0.0125, -0.025], color: '#23262c', mat: 'plastic' })
    g.add(base.mesh())
    const lid = new T.Group()
    lid.position.set(0, 0.012, -0.108)
    lid.add(new Model({ color: c, mat: 'metal' }).slab([[-0.16, 0], [0.16, 0], [0.16, 0.215], [-0.16, 0.215]], 0.007, { round: 0.012, bevel: 0.002 }).mesh())
    const kind = o.screen ?? 'work'
    const s = canvasPane(this, 0.306, 0.196, 900, (x, w, h, t) => (typeof kind === 'function' ? kind : SCREENS[kind])(x, w, h, t, o), 1.2, true)
    s.position.set(0, 0.109, 0.0042)
    lid.add(s)
    g.add(lid)
    g.open = o.open ?? 1
    g.glow = 1
    const l = this.lamp({ at: [0, 0.16, 0.12], color: '#bcd2ff', power: 0, reach: 2, in: g })
    this.tick(() => {
      lid.rotation.x = (90 - g.open * 108) * DEG
      s.set(1.3 * g.glow * smooth(0.1, 0.5, g.open))
      l.power = 0.06 * g.glow * g.open * g.scale.x
    })
    return g
  }
  /** Words that shine: for a shop, a clock, a number in a picture. Never for what is being said. */
  S_.sign = function (text, o = {}) {
    const h = o.height ?? 0.3
    const n = String(text).length
    const w = h * (0.72 * n + 0.6)
    const g = this.group(o)
    const s = canvasPane(this, w, h * 1.3, min(2048, 220 * n + 200), (x, a, b) => {
      x.textAlign = 'center'
      x.textBaseline = 'middle'
      x.font = `${o.weight ?? 700} ${b * 0.72}px ${FONT}`
      x.fillStyle = '#fff'
      x.fillText(typeof g.text === 'function' ? g.text() : g.text, a / 2, b * 0.53)
    }, 1, true)
    s.material.userData.base = col(o.color ?? 'accent')
    g.text = text
    g.power = o.power ?? 2.4
    g.add(s)
    if (o.board) g.add(new Model({ color: o.board === true ? 'black' : o.board, mat: 'plastic' }).box(w * 1.04, h * 1.45, 0.06, { r: 0.02, at: [0, 0, -0.035] }).mesh())
    this.tick(() => s.set(g.power))
    return g
  }

  S_.hand = function (o = {}) {
    const g = this.group(o)
    const inner = new T.Group()
    const y = vec(o.point ?? [0, 0.35, -1]).normalize()
    const z = vec(o.palm ?? [0, -1, 0])
    z.addScaledVector(y, -z.dot(y)).normalize()
    const x = new T.Vector3().crossVectors(y, z)
    inner.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
    g.add(inner)
    const skin = o.skin ?? 'skin2'
    const m = solid(new T.BufferGeometry(), mats().solid)
    const flip = new T.Group()
    if ((o.side ?? 'R') === 'L') flip.scale.x = -1
    flip.add(m)
    flip.scale.multiplyScalar(1.1)
    // The middle of the palm is the point that is placed.
    flip.position.y = -0.06
    inner.add(flip)
    const arm = new Model({ color: skin, mat: 'skin' })
    const S = o.sleeve === undefined ? 'accent' : o.sleeve
    arm.tube([[0, 0.012, 0], [0, -0.05, 0], [0, -0.12, 0], [0, -0.24, 0.004], [0, -0.42, 0.01]], u => lerp(0.0225, 0.036, smooth(0.1, 0.8, u)), { n: 28, steps: 24 })
    if (S) {
      const r = [[-0.085, 0.029], [-0.0855, 0.034], [-0.092, 0.036], [-0.118, 0.0362], [-0.126, 0.0368], [-0.135, 0.0405], [-0.17, 0.0435], [-0.26, 0.0465], [-0.46, 0.052]]
      arm.loft(r.map(([y0, q], k) => ringY(y0, q, q * 0.94, { n: 40, square: 2.1, z: 0.002 })).reverse(), { color: S, mat: 'fabric' })
      arm.loft([[-0.127, 0.036], [-0.12, 0.0378], [-0.104, 0.038], [-0.09, 0.0373], [-0.0855, 0.034]].map(([y0, q]) => ringY(y0, q, q * 0.94, { n: 40, square: 2.1, z: 0.002 })), { color: Kit.shade(S, -0.14), mat: 'fabric' })
    }
    flip.add(arm.mesh())
    g.curl = o.curl ?? 0.35
    this.tick(() => {
      m.geometry = handFor(g.fit ? mixed(g.fit.open, g.fit.closed, clamp(g.closed ?? 1)) : curled(clamp(g.curl), 0.16, o.pointing), skin, 2)
    })
    /** Closes the hand on a thing. turn: which side of it looks to the palm, in degrees. */
    g.hold = (t, h = {}) => {
      const it = t instanceof Model ? Object.assign(t.mesh(), { isGrip: t.isGrip, grip: t.grip }) : t
      if (h.grip) it.grip = h.grip
      it.position.set(0, 0, 0)
      it.rotation.set(0, 0, 0)
      const good = { g: it, how: gripOf(it) }, how = good.how, S1 = o.side ?? 'R', a = (h.turn ?? 0) * DEG
      const flat = how.kind === 'flat' || how.kind === 'phone' || how.kind === 'tips'
      let X1, z1 = new T.Vector3(sin(a), 0, cos(a))
      const O = { scale: 1.1, close: flat ? 'flat' : 'wrap', at: how.at.clone() }
      if (flat) {
        const N = how.kind === 'phone' ? Z.clone() : how.along.clone(), half = how.box.getSize(new T.Vector3()).multiplyScalar(0.5)
        const y1 = how.kind === 'tips' ? Y.clone().negate() : abs(N.y) > 0.5 ? new T.Vector3(sin(a), 0, cos(a)) : new T.Vector3(sin(a), cos(a), 0)
        z1 = N
        X1 = S1 === 'L' ? y1.clone().cross(N).negate() : y1.clone().cross(N)
        const ext = abs(half.x * y1.x) + abs(half.y * y1.y) + abs(half.z * y1.z)
        if (how.kind === 'tips') O.cy = 0.125
        else (O.at.addScaledVector(y1, how.kind === 'phone' ? -0.02 : -ext)), (O.cy = how.kind === 'phone' ? 0.098 : lerp(0.118, 0.086, smooth(0.03, 0.08, ext * how.s)))
      } else {
        X1 = how.along.clone()
        if (abs(z1.dot(X1)) > 0.9) z1 = Y.clone().negate()
        if (how.kind === 'sides') O.at.set(-how.box.max.x * z1.x, how.at.y, -how.box.max.z * z1.z)
      }
      const f = fit(good, S1, X1, z1, O)
      g.fit = f
      inner.add(it)
      it.quaternion.copy(f.q).invert()
      it.position.set(0, -0.06, 0).sub(f.o.clone().applyQuaternion(it.quaternion))
      return g
    }
    return g
  }

  const RIM = 0.165
  S_.car = function (o = {}) {
    const g = this.group(o)
    const c = o.color ?? 'second'
    const dark = '#1b1d22'
    const b = new Model({ color: c, mat: 'paint' })
    const arch = (z, r = 0.4, y = 0.33, n = 9) => Array.from({ length: n }, (_, k) => [z + r * cos((k / (n - 1)) * PI), y + r * sin((k / (n - 1)) * PI)])
    const across = { rot: [0, -90, 0] }
    // Outlines are drawn from the side: [towards the front, up]. rot turns them so the front is +z.
    const S2 = (pts, w, m = {}) => b.slab(pts, w, { bevel: 0.05, round: 0.09, ...across, ...m })
    S2([[0.83, 0.3, 0.02], [0.83, 0.95, 0.02], [1.12, 0.945, 0.2], [1.72, 0.85, 0.3], [2.03, 0.7, 0.14], [2.07, 0.5, 0.1], [2.04, 0.28, 0.06], [1.79, 0.25, 0.01], ...arch(1.36, 0.365).map(p => [...p, 0.02]), [0.84, 0.25, 0.01]], 1.76)
    S2([[-2.04, 0.3, 0.06], [-1.79, 0.27, 0.01], ...arch(-1.36, 0.365).reverse().map(p => [...p, 0.02]), [-0.85, 0.27, 0.01], [-0.83, 0.97, 0.02], [-1.5, 0.98, 0.2], [-1.99, 0.92, 0.12], [-2.07, 0.66, 0.12]].reverse(), 1.76)
    // The sides between the wheels, thin, so there is a real inside.
    for (const s of [-1, 1]) {
      b.slab([[-0.9, 0.24], [0.9, 0.24], [0.9, 0.36], [-0.9, 0.36]], 0.13, { ...across, at: [s * 0.79, 0, 0], bevel: 0.03, round: 0.02 })
      b.slab([[-0.95, 0.3], [-0.28, 0.3], [-0.24, 0.96], [-0.95, 0.98]], 0.1, { ...across, at: [s * 0.815, 0, 0], bevel: 0.035, round: 0.02 })
      b.tube([[s * 0.78, 0.93, 0.95], [s * 0.72, 1.18, 0.62], [s * 0.64, 1.4, 0.24]], 0.03, { mat: 'paint' })
      b.tube([[s * 0.79, 0.94, -0.27], [s * 0.72, 1.2, -0.29], [s * 0.645, 1.41, -0.32]], 0.03, { color: dark, mat: 'gloss' })
      b.tube([[s * 0.77, 0.95, -1.42], [s * 0.71, 1.2, -1.18], [s * 0.63, 1.38, -0.92]], 0.042, { mat: 'paint' })
      b.tube([[s * 0.64, 1.395, 0.26], [s * 0.655, 1.43, -0.2], [s * 0.64, 1.39, -0.95]], 0.034, { mat: 'paint' })
      b.box(0.02, 0.022, 0.5, { at: [s * 0.885, 0.74, 1.35], color: dark, mat: 'rubber', r: 0.005 })
    }
    b.slab([[0.3, 1.385, 0.02], [0.27, 1.415, 0.04], [-0.3, 1.452, 0.5], [-0.93, 1.405, 0.04], [-1.0, 1.365, 0.02], [-0.3, 1.41, 0.5]], 1.3, { ...across, bevel: 0.016 })
    const under = 0.255
    b.box(1.6, 0.05, 2.0, { at: [0, under - 0.025, 0], color: dark, mat: 'rubber' })
    b.box(1.5, 0.1, 0.05, { at: [0, 0.4, 2.055], color: dark, mat: 'plastic', r: 0.03 })
    b.box(0.86, 0.075, 0.03, { at: [0, 0.635, 2.06], color: '#0f1114', mat: 'gloss', r: 0.02 })
    b.box(0.44, 0.1, 0.015, { at: [0, 0.42, 2.085], color: 'cream', mat: 'plastic', r: 0.01 }).box(0.44, 0.1, 0.015, { at: [0, 0.6, -2.075], color: 'cream', mat: 'plastic', r: 0.01 })
    // Inside: dashboard, pedals, and a dark wall in front of the feet. The seats and the wheel are things of their own.
    b.box(1.5, 0.52, 0.02, { at: [0, 0.5, 0.815], color: '#1c1d22', mat: 'rubber' })
    for (const x of [0.3, 0.42]) b.box(0.07, 0.1, 0.02, { at: [x, 0.4, 0.785], rot: [28, 0, 0], r: 0.008, color: '#3a3b44', mat: 'rubber' })
    b.box(1.3, 0.16, 0.5, { at: [0, 0.44, -0.82], r: 0.06, color: '#2e2f36', mat: 'leather' })
    b.box(1.46, 0.2, 0.36, { at: [0, 0.83, 0.78], r: 0.07, color: '#26282e', mat: 'leather' })
    g.wheel = this.group({ in: g, at: [0.38, 0.885, 0.42], tip: 24 })
    g.wheel.grip = { kind: 'bar', along: 'x' }
    g.wheel.add(new Model({ color: '#15161a', mat: 'leather' }).ring(RIM, 0.0155).tube([[0, 0, 0.01], [0, 0.02, 0.24]], 0.022).box(0.3, 0.05, 0.02, { color: '#1c1d22', r: 0.008 }).box(0.045, 0.16, 0.018, { at: [0, -0.08, 0], color: '#1c1d22', r: 0.008 }).mesh())
    g.add(b.mesh())
    // Doors: x side, hinge at the front.
    const doors = [1, -1].map(s => {
      const h = new T.Group()
      h.position.set(s * 0.82, 0, 0.86)
      const d = new Model({ color: c, mat: 'paint' })
      d.slab([[-1.09, 0.31], [-0.02, 0.31], [-0.02, 0.945], [-1.06, 0.96]], 0.1, { ...across, bevel: 0.035, round: 0.03 })
      d.box(0.03, 0.03, 0.17, { at: [s * 0.055, 0.8, -0.9], color: 'steel', mat: 'metal', r: 0.012 })
      d.box(0.1, 0.13, 0.08, { at: [s * 0.13, 0.99, -0.06], color: c, mat: 'paint', r: 0.035 })
      d.box(0.03, 0.4, 0.8, { at: [-s * 0.06, 0.62, -0.55], color: '#2b2c33', mat: 'leather', r: 0.012 })
      h.add(d.mesh())
      h.add(glassMesh(pane([-s * 0.02, 0.95, -1.1], [-s * 0.02, 0.95, 0.03], [-s * 0.14, 1.38, -0.56], [-s * 0.14, 1.4, -1.14])))
      g.add(h)
      return h
    })
    g.add(glassMesh(pane([-0.76, 0.93, 0.95], [0.76, 0.93, 0.95], [0.63, 1.4, 0.26], [-0.63, 1.4, 0.26])))
    g.add(glassMesh(pane([0.74, 0.96, -1.42], [-0.74, 0.96, -1.42], [-0.62, 1.38, -0.95], [0.62, 1.38, -0.95])))
    for (const s of [-1, 1]) g.add(glassMesh(pane([s * 0.79, 0.95, -1.36], [s * 0.79, 0.95, -0.28], [s * 0.65, 1.4, -0.32], [s * 0.645, 1.38, -0.94])))
    const wheels = []
    for (const s of [-1, 1])
      for (const z of [1.36, -1.36]) {
        const m = new Model()
        m.lathe([[0.2, -0.095], [0.29, -0.105], [0.325, -0.085], [0.335, -0.04], [0.335, 0.04], [0.325, 0.085], [0.29, 0.105], [0.2, 0.095]], { color: '#17181b', mat: 'rubber', rot: [0, 0, 90] })
        m.cyl(0.205, 0.13, { color: 'steel', mat: 'metal', rot: [0, 0, 90], bevel: 0.02 })
        for (let k = 0; k < 5; k++) m.box(0.03, 0.17, 0.055, { at: [s * 0.068, 0.095 * cos((k / 5) * PI * 2), 0.095 * sin((k / 5) * PI * 2)], rot: [(k / 5) * 360, 0, 0], color: '#5d626a', mat: 'metal', r: 0.012 })
        const w0 = new T.Group()
        w0.position.set(s * 0.77, 0.335, z)
        w0.add(m.mesh())
        g.add(w0)
        wheels.push(w0)
      }
    const lampGeo = (x, y, z, w, h) => boxGeo(w, h, 0.05, 0.02).translate(x, y, z)
    const heads = [-1, 1].map(s => shine(lampGeo(s * 0.63, 0.665, 2.035, 0.3, 0.115), '#fff0d6', 1))
    const tails = [-1, 1].map(s => shine(lampGeo(s * 0.62, 0.76, -2.055, 0.34, 0.085), '#ff3b2a', 1))
    heads.concat(tails).forEach(x => g.add(x))
    const spots = [-1, 1].map(s => this.lamp({ at: [s * 0.55, 0.66, 2.08], to: [s * 0.6, 0.0, 9], color: '#ffe6c2', angle: 20, power: 0, reach: 11, in: g, beam: o.beams ? 0.16 : 0 }))
    const cabin = this.lamp({ at: [0, 1.25, 0.2], color: '#ffcf9d', power: 0, reach: 2, in: g })
    g.beams = o.beams ?? 0
    g.tails = o.tails ?? 0.6
    g.door = o.door ?? 0
    g.cabin = o.cabin ?? 0
    g.drive = 0
    // Where people sit: put them in with { in: car.seat, pose: 'drive' }. Like in a real car the seat is set for whoever sits there.
    const seat = x => {
      const q = this.group({ in: g, at: [x, 0, 0.05] }), chair = new T.Group(), back = new T.Group(), rest = new T.Group(), leather = { color: '#33343c', mat: 'leather' }
      chair.add(new Model(leather).box(0.5, 0.14, 0.5, { at: [0, -0.07, 0.05], r: 0.06, rot: [-6, 0, 0] }).mesh(), back)
      back.position.set(0, -0.04, -0.155)
      back.add(new Model(leather).box(0.48, 0.64, 0.14, { at: [0, 0.29, -0.07], r: 0.06 }).mesh(), rest)
      rest.add(new Model({ color: '#3a3b44', mat: 'leather' }).box(0.26, 0.17, 0.09, { r: 0.04 }).tube([[-0.07, -0.22, 0], [-0.07, 0, 0]], 0.008, { color: 'steel', mat: 'metal', n: 8 }).tube([[0.07, -0.22, 0], [0.07, 0, 0]], 0.008, { color: 'steel', mat: 'metal', n: 8 }).mesh())
      q.add(chair)
      q.rise = under
      // Tall people sit lower, further back and lean back more.
      q.fitTo = s => {
        const k = clamp((s - 0.9) / 0.234)
        return { top: lerp(0.45, 0.31, k), z: lerp(0.06, -0.05, k), tilt: lerp(14, 22, k), feet: 0.57 }
      }
      q.setUp = s => {
        const f = q.fitTo(s)
        chair.position.set(0, f.top, f.z)
        back.rotation.x = -f.tilt * DEG
        rest.position.set(0, clamp(0.68 * s + 0.09, 0.68, 0.84), -0.085)
      }
      q.setUp(1)
      return q
    }
    g.seat = seat(0.38)
    g.seat2 = seat(-0.38)
    g.seat.wheel = g.wheel
    this.tick(() => {
      for (const q of [g.seat, g.seat2]) { const p = q.children.find(x => x.isPerson); if (p) q.setUp(p.scale.y) }
      doors[0].rotation.y = -g.door * 62 * DEG
      heads.forEach(x => x.set(0.5 + g.beams * 7))
      tails.forEach(x => x.set(0.35 + g.tails * 4))
      spots.forEach(l => (l.power = g.beams * 0.9))
      cabin.power = g.cabin * 0.16
      const z = g.position.z * cos(g.rotation.y) + g.position.x * sin(g.rotation.y)
      wheels.forEach(x => (x.rotation.x = (g.rolled ?? z) / 0.335))
    })
    return g
  }

  /**
   * A road that winds through its points. { points: [[x, z], ...], w, lines }. It has a soft edge of gravel and lies on the
   * land. road.at(u) tells where it is (0 is its beginning, 1 its end); w.drive(car, road, ...) lets a car follow it.
   */
  S_.road = function (o = {}) {
    const g = this.group({}), w = o.w ?? 3.6, half = w / 2
    const pts = (o.points ?? [[0, 14], [0, -40]]).map(p => new T.Vector3(p[0], 0, p[1]))
    const curve = new T.CatmullRomCurve3(pts, false, 'centripetal'), long = curve.getLength(), n = clamp(ceil(long / 0.3), 12, 900)
    const F = field(o.seed ?? 3), path = Array.from({ length: n + 1 }, (_, i) => { const p = curve.getPointAt(i / n), d = curve.getTangentAt(i / n); return { p, nx: d.z, nz: -d.x, turn: atan2(d.x, d.z) / DEG } })
    g.userData.soft = true
    g.path = path.map(q => [q.p.x, q.p.z])
    g.width = w
    g.long = long
    g.at = u => { const x = clamp(u) * n, i = min(n - 1, floor(x)), a = path[i], b = path[i + 1], f = x - i; return { x: lerp(a.p.x, b.p.x, f), z: lerp(a.p.z, b.p.z, f), turn: turnTo(a.turn * DEG, b.turn * DEG, f) / DEG } }
    ;(this.roads ??= []).push(g)
    this.later.push(() => {
      const L = this.land_, y = (x, z) => (L ? L.y(x, z) : 0), m = new Model()
      // From the grass over the gravel to the crown and down again. The outer edge lies under the ground, so there is no seam.
      const strip = (cols, color, mat, from = 0, to = n, lift = 0) => {
        const P = [], I = [], k = cols.length
        for (let i = from; i <= to; i++) {
          const q = path[i]
          cols.forEach(([off, h, loose]) => {
            const e = off + (loose ? (F.sum(q.p.x * 1.7 + off, q.p.z * 1.7, 2) - 0.5) * loose : 0), x = q.p.x + q.nx * e, z = q.p.z + q.nz * e
            P.push(x, y(x, z) + h + lift, z)
          })
          if (i > from) for (let c = 0; c < k - 1; c++) { const a = (i - from - 1) * k + c, b = a + k; I.push(a, a + 1, b, a + 1, b + 1, b) }
        }
        const geo = new T.BufferGeometry()
        geo.setAttribute('position', new T.Float32BufferAttribute(P, 3))
        geo.setIndex(I)
        geo.computeVertexNormals()
        if (geo.attributes.normal.getY(0) < 0) { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; geo.setIndex(I); geo.computeVertexNormals() }
        m.add(geo, { color, mat })
      }
      strip([[-half - 0.62, -0.09, 0.4], [-half - 0.26, 0.012, 0.22], [-half + 0.1, 0.03, 0]], o.edge ?? '#6d6558', 'stone')
      strip([[half - 0.1, 0.03, 0], [half + 0.26, 0.012, 0.22], [half + 0.62, -0.09, 0.4]], o.edge ?? '#6d6558', 'stone')
      strip([[-half - 0.04, 0.026, 0.1], [-half * 0.5, 0.045, 0], [0, 0.056, 0], [half * 0.5, 0.045, 0], [half + 0.04, 0.026, 0.1]], o.color ?? '#3d434a', [0.88, 0, 0, 0.8, 8])
      if (o.lines !== false) {
        const dash = max(2, Math.round((1.5 * n) / long)), gap = Math.round((3.6 * n) / long)
        for (let i = 2; i + dash < n; i += dash + gap) strip([[-0.055, 0.056, 0], [0.055, 0.056, 0]], '#d9d4c6', 'paint', i, i + dash, 0.005)
      }
      const mesh = m.mesh()
      mesh.castShadow = false
      g.add(mesh)
    })
    return g
  }
  /** Lets a car follow a road: { from, to } are parts of the road (0 to 1), `at` and `dur` seconds, `side` metres to the right of the middle. */
  S_.drive = function (car, road, o = {}) {
    const from = o.from ?? 0, to = o.to ?? 1, at = o.at ?? 0, dur = o.dur ?? this.length, e = ease(o.e ?? 'none'), back = to < from
    this.tick(t => {
      const u = lerp(from, to, e(clamp((t - at) / dur))), q = road.at(u), r = (q.turn + (back ? 180 : 0)) * DEG, side = o.side ?? road.width * 0.22
      const x = q.x - cos(r) * side, z = q.z + sin(r) * side
      car.position.set(x, 0.05, z)
      car.rotation.y = r
      car.rolled = abs(u - from) * road.long
    })
    return this
  }

  /** The front of a building with a glass door and lit windows: a gym, a cafe, a shop, a clinic. Faces +z. */
  S_.shopfront = function (o = {}) {
    const g = this.group(o)
    const W0 = o.w ?? 7, H0 = o.h ?? 4.6, dw = 0.95, dh = 2.25
    const wall = groundMat(o.wall ?? 'brick', { color: o.color ?? { brick: 'brick', concrete: 'concrete', plain: 'second' }[o.wall ?? 'brick'], color2: o.color2 ?? (o.wall && o.wall !== 'brick' ? undefined : '#3a2c28') })
    const D = 0.35
    const piece = (w, h, x, y) => {
      const m = solid(boxGeo(w, h, D, 0.012).translate(x, y, -D / 2), wall)
      g.add(this.wall(m))
    }
    const winW = min(1.7, (W0 / 2 - dw - 0.7) * 0.8), wx = dw + 0.42 + winW / 2
    const winY = 0.75, winH = 1.55
    piece(W0, H0 - dh, 0, dh + (H0 - dh) / 2)
    for (const s of [-1, 1]) {
      const a = dw, b = wx - winW / 2, c = wx + winW / 2, d = W0 / 2
      piece(b - a, dh, (s * (a + b)) / 2, dh / 2)
      piece(d - c, dh, (s * (c + d)) / 2, dh / 2)
      piece(winW, winY, s * wx, winY / 2)
      piece(winW, dh - winY - winH + 0.0001, s * wx, (winY + winH + dh) / 2)
    }
    const f = new Model({ color: o.frame ?? '#22252b', mat: 'metal' })
    for (const s of [-1, 1]) {
      f.box(0.09, dh, 0.14, { at: [s * (dw + 0.0), dh / 2, -0.12], r: 0.012 })
      f.box(winW + 0.12, 0.07, 0.2, { at: [s * wx, winY, 0.0], r: 0.015 })
      f.box(winW + 0.06, 0.05, 0.1, { at: [s * wx, winY + winH, -0.1], r: 0.01 })
      f.box(0.05, winH, 0.1, { at: [s * wx, winY + winH / 2, -0.12], r: 0.01 })
      for (const q of [-1, 1]) f.box(0.05, winH, 0.1, { at: [s * wx + (q * winW) / 2, winY + winH / 2, -0.1], r: 0.01 })
    }
    f.box(dw * 2 + 0.18, 0.1, 0.16, { at: [0, dh + 0.02, -0.12], r: 0.012 })
    f.box(dw * 2 + 0.9, 0.09, 0.85, { at: [0, dh + 0.36, 0.38], r: 0.03, color: o.awning ?? '#2a2d34' })
    f.box(dw * 2 + 0.5, 0.05, 0.9, { at: [0, 0.02, 0.35], r: 0.015, color: 'concrete', mat: 'concrete' })
    f.box(0.5, 0.1, 0.24, { at: [0, dh + 0.27, 0.42], r: 0.03 })
    f.box(W0 + 0.16, 0.16, D + 0.16, { at: [0, H0, -D / 2], r: 0.02, color: '#33363d', mat: 'concrete' })
    g.add(f.mesh())
    // A warm room behind the glass, drawn as soft shapes so it never looks empty.
    const inC = o.inside ?? '#ffc27d'
    const back = paintGeo(new T.PlaneGeometry(W0 - 0.3, dh).translate(0, dh / 2, -2.6), 1024, 340, indoors(inC, o.seed ?? 3), 1)
    g.add(back)
    const room = new Model({ color: '#4a3f38', mat: 'matte' })
    room.box(W0 - 0.4, 0.05, 2.6, { at: [0, 0.0, -1.6], color: '#6a5343', mat: 'wood' }).box(W0 - 0.4, 0.05, 2.4, { at: [0, dh + 0.05, -1.5], color: '#3a322d' })
    // A counter on one side, shelves on the other, round lamps.
    room.box(1.7, 0.92, 0.45, { at: [-W0 / 2 + 1.35, 0.46, -1.75], color: '#8a5f3f', mat: 'wood', r: 0.03 }).box(1.8, 0.05, 0.55, { at: [-W0 / 2 + 1.35, 0.94, -1.75], color: '#d8cbb4', mat: 'ceramic', r: 0.02 })
    for (const [x, h, c] of [[-0.5, 0.26, 'accent'], [-0.1, 0.18, '#efe6d6'], [0.35, 0.32, '#4a5560']]) room.cyl(0.09, h, { at: [-W0 / 2 + 1.35 + x, 0.97 + h / 2, -1.75], color: c, mat: 'ceramic' })
    for (const y of [0.45, 0.95, 1.45]) room.box(1.6, 0.04, 0.3, { at: [W0 / 2 - 1.35, y, -2.1], color: '#6d4c34', mat: 'wood', r: 0.01 })
    for (const [x, w1, c] of [[-0.42, 0.52, 'accent'], [0.24, 0.4, 'second']]) room.box(w1 + 0.06, 0.66, 0.03, { at: [x, 1.42, -2.55], color: '#2b2420', r: 0.008 }).box(w1, 0.6, 0.035, { at: [x, 1.42, -2.545], color: c, r: 0.004 }).ball(w1 * 0.3, { at: [x, 1.36, -2.53], size: [1, 1, 0.05], color: 'cream' })
    room.box(1.3, 0.42, 0.4, { at: [-0.1, 0.24, -2.3], color: '#7d4f39', mat: 'fabric', r: 0.08 })
    const r = Kit.random(o.seed ?? 3)
    for (let k = 0; k < 15; k++) {
      const h = 0.14 + r() * 0.2
      room.box(0.14 + r() * 0.1, h, 0.16, { at: [W0 / 2 - 2.05 + (k % 5) * 0.34 + r() * 0.06, [0.47, 0.97, 1.47][floor(k / 5)] + h / 2, -2.1], color: ['accent', 'second', '#d9cdb8', '#7c4b3c', '#3b444d'][floor(r() * 5)], r: 0.02 })
    }
    g.add(room.mesh())
    const leaves = [-1, 1].map(s => {
      const h = new T.Group()
      h.position.set(s * (dw - 0.045), 0, -0.12)
      const w1 = dw - 0.06
      const m = new Model({ color: o.frame ?? '#2b2f36', mat: 'metal' })
      const cx = -s * (w1 / 2)
      m.box(0.08, dh - 0.05, 0.05, { at: [-s * 0.04, dh / 2, 0], r: 0.01 }).box(0.08, dh - 0.05, 0.05, { at: [-s * (w1 - 0.04), dh / 2, 0], r: 0.01 }).box(w1, 0.1, 0.05, { at: [cx, dh - 0.07, 0], r: 0.01 }).box(w1, 0.2, 0.05, { at: [cx, 0.11, 0], r: 0.01 })
      m.tube([[-s * (w1 - 0.12), 0.85, 0.09], [-s * (w1 - 0.12), 1.35, 0.09]], 0.016, { color: 'steel', mat: 'chrome' })
      for (const y of [0.88, 1.32]) m.tube([[-s * (w1 - 0.12), y, 0.02], [-s * (w1 - 0.12), y, 0.09]], 0.011, { color: 'steel', mat: 'chrome' })
      h.add(m.mesh())
      h.add(glassMesh(new T.PlaneGeometry(w1 - 0.1, dh - 0.3).translate(cx, dh / 2 + 0.05, 0)))
      g.add(h)
      return h
    })
    for (const s of [-1, 1]) g.add(glassMesh(new T.PlaneGeometry(winW, winH).translate(s * wx, winY + winH / 2, -0.1)))
    const bulb = shine(boxGeo(0.4, 0.035, 0.16, 0.015).translate(0, dh + 0.205, 0.42), o.lampColor ?? '#ffc887', 1)
    g.add(bulb)
    g.lamp = this.lamp({ at: [0, dh + 0.18, 0.45], to: [0, 0, 1.05], color: o.lampColor ?? '#ffbe78', angle: 52, power: 1, reach: 6, in: g, beam: o.beam ?? 0.16, weight: 1.6 })
    const spill = this.lamp({ at: [0, 1.6, -1.2], to: [0, 0.0, 3.2], color: inC, angle: 40, power: 0, reach: 7, in: g })
    if (o.sign) g.sign = this.sign(o.sign, { at: [0, dh + 1.05, 0.06], height: o.signHeight ?? 0.55, color: o.signColor ?? 'accent', power: 2.6, in: g })
    const globes = [-W0 / 2 + 1.0, -W0 / 2 + 1.75, W0 / 2 - 1.7].map(x => shine(new T.SphereGeometry(0.085, 20, 14).translate(x, 1.85, -1.4), '#ffdca8', 1))
    globes.forEach(x => g.add(x))
    const warm = this.lamp({ at: [0, 1.9, -1.2], color: inC, power: 0, reach: 5, in: g })
    g.open = o.open ?? 0
    g.glow = o.glow ?? 1
    g.light = o.light ?? 1
    this.tick(() => {
      leaves.forEach((h, k) => (h.rotation.y = (k ? 1 : -1) * g.open * 88 * DEG))
      back.set(0.025 + 0.62 * g.glow)
      globes.forEach(x => x.set(0.1 + 4.5 * g.glow))
      warm.power = 0.55 * g.glow
      bulb.set(0.1 + 7 * g.light)
      g.lamp.power = 1.0 * g.light
      spill.power = 0.75 * g.glow * (0.25 + 0.75 * g.open)
    })
    // Everything inside waits here: camera goes in through z = 0.
    return g
  }

  /** Three walls and a floor, open towards +z like a stage. */
  S_.room = function (o = {}) {
    const g = this.group(o)
    const W0 = o.w ?? 5, D = o.d ?? 4.4, H0 = o.h ?? 2.9, t = 0.14
    const wc = o.color ?? `#${mix('ground', 'second', 0.55).lerp(new T.Color('#8d8a86'), 0.25).getHexString()}`
    const wall = groundMat(o.wall ?? 'plain', { color: wc, color2: o.color2, scale: o.wallScale })
    const fl = groundMat(o.floor ?? 'planks', { color: o.floorColor ?? { planks: '#7d5638', tiles: '#8a8d92', carpet: 'second', concrete: '#66686e' }[o.floor ?? 'planks'] })
    const floor = new T.Mesh(new T.PlaneGeometry(W0, D + 6).rotateX(-PI / 2).translate(0, 0.012, 3), fl)
    floor.receiveShadow = true
    g.add(floor)
    const win = o.window === false ? null : { x: 0.0, y: 1.0, w: 1.3, h: 1.35, side: 'back', ...(typeof o.window === 'object' ? o.window : {}) }
    const walls = [], HALL = 1.15
    // A window never sits behind a door. It moves aside, and where there is no space for it there is none.
    const beside = ({ len, hole, doors }) => {
      const far = (d, q) => (d.w + q) / 2 + 0.3
      const free = (x, q) => doors.every(d => hole.y > d.h + 0.2 || abs(x - d.x) > far(d, q) - 1e-6)
      if (!hole || free(hole.x, hole.w)) return hole
      for (const k of typeof o.window === 'object' ? [1, 0.8, 0.6] : [1]) {
        const q = hole.w * k, all = doors.flatMap(d => [d.x + far(d, q), d.x - far(d, q)]).filter(x => abs(x) + q / 2 + 0.2 < len / 2 && free(x, q))
        if (all.length) return { ...hole, w: q, x: all.sort((m, n) => abs(m - hole.x) - abs(n - hole.x))[0] }
      }
      return null
    }
    // One wall, open where its window and its doors are. It is built again when a door is put into it.
    const raise = w => {
      if (w.h) {
        g.remove(w.h)
        this.walls = this.walls.filter(q => q.obj !== w.h)
        this.lamps = this.lamps.filter(q => q !== w.lamp)
        this.ticks = this.ticks.filter(q => q !== w.tick)
      }
      const { len, doors } = w, hole = beside(w), h = (w.h = new T.Group())
      w.place(h)
      const box = (w, hh, x, y) => w > 0.001 && hh > 0.001 && h.add(solid(boxGeo(w, hh, t, 0).translate(x, y, -t / 2), wall))
      const cuts = doors.map(d => ({ a: d.x - d.w / 2 - 0.05, b: d.x + d.w / 2 + 0.05, y: 0, top: d.h + 0.05 }))
      if (hole) cuts.push({ a: hole.x - hole.w / 2, b: hole.x + hole.w / 2, y: hole.y, top: hole.y + hole.h })
      const xs = [-len / 2, len / 2, ...cuts.flatMap(c => [c.a, c.b])].map(x => clamp(x, -len / 2, len / 2)).sort((a, b) => a - b)
      for (let k = 0; k + 1 < xs.length; k++) {
        const x = (xs[k] + xs[k + 1]) / 2
        let y = 0
        for (const c of [...cuts.filter(c => c.a < x && c.b > x).sort((a, b) => a.y - b.y), { y: H0, top: H0 }]) {
          box(xs[k + 1] - xs[k], c.y - y, x, (y + c.y) / 2)
          y = max(y, c.top)
        }
      }
      if (hole) {
        const f = new Model({ color: '#d9d4c9', mat: 'plastic' })
        const c = hole.y + hole.h / 2
        for (const s of [-1, 1]) f.box(0.07, hole.h + 0.12, 0.2, { at: [hole.x + (s * hole.w) / 2, c, -0.06], r: 0.012 }).box(hole.w + 0.12, 0.07, 0.2, { at: [hole.x, c + (s * hole.h) / 2, -0.06], r: 0.012 })
        f.box(0.035, hole.h, 0.04, { at: [hole.x, c, -0.08], r: 0.008 }).box(hole.w, 0.035, 0.04, { at: [hole.x, c + 0.1, -0.08], r: 0.008 }).box(hole.w + 0.26, 0.045, 0.22, { at: [hole.x, hole.y - 0.05, 0.05], r: 0.015 })
        h.add(f.mesh())
        // Next to a door the picture of the outside stays close behind the window, or it would be seen through the door.
        const more = doors.length ? 0.1 : 0.9
        const out = paintGeo(new T.PlaneGeometry(hole.w + more, min(hole.h + min(more, 0.7), 2 * (H0 - 0.05 - c))).translate(hole.x, c, doors.length ? -t - 0.02 : -0.4), 420, 420, outside(hole.color ?? '#86a8dc', o.seed ?? 6, hole.day), 1)
        h.add(out)
        const l = (w.lamp = this.lamp({ at: [hole.x + 0.5, c + 1.0, -2.2], to: [hole.x - 0.35, 0, 1.5], color: hole.color ?? '#a9c6ff', angle: 26, power: 0, reach: 7, in: h, weight: 1.4 }))
        g.window ??= hole.power ?? 0.6
        this.tick((w.tick = () => {
          out.set(0.04 + g.window * (hole.day ? 2.2 : 1.5))
          l.power = g.window * 2.0
        }))
      }
      const foot = new Model({ color: Kit.shade(wc, 0.18), mat: 'matte' })
      let from = -len / 2
      for (const d of [...doors].sort((a, b) => a.x - b.x).concat(null)) {
        const to = d ? d.x - d.w / 2 - 0.09 : len / 2
        if (to - from > 0.02) foot.box(to - from, 0.1, 0.03, { at: [(from + to) / 2, 0.05, 0.012], r: 0.008 })
        if (d) from = d.x + d.w / 2 + 0.09
      }
      for (const d of doors) {
        // Behind the opening it is bright, and deep enough to stand there and come in.
        const W1 = d.w + 0.5, H1 = d.h + 0.25, geo = new T.BoxGeometry(W1, H1, HALL).translate(d.x, H1 / 2, -t - HALL / 2), I = [...geo.index.array]
        geo.setIndex([...I.slice(0, 18), ...I.slice(30, 36)])
        const glow = shine(geo, d.door.light, 1), way = new T.Mesh(new T.PlaneGeometry(W1, t + HALL).rotateX(-PI / 2).translate(d.x, 0.012, -(t + HALL) / 2), fl)
        glow.material.side = T.BackSide
        way.receiveShadow = true
        for (const q of [glow, way]) (q.userData.guest = h), h.add(q)
        d.door.back.removeFromParent()
        d.door.back = glow
        // A door a little in front of the wall: its frame reaches back to it.
        const gap = d.z - 0.07 * d.s
        if (gap > 0.005) {
          const f = new Model({ color: d.door.frame, mat: 'plastic' }), y = d.h + 0.1 * d.s
          for (const s of [-1, 1]) f.box(0.1 * d.s, y, gap, { at: [d.x + s * (d.w / 2 + 0.05 * d.s), y / 2, gap / 2], r: 0 })
          h.add(f.box(d.w + 0.2 * d.s, 0.1 * d.s, gap, { at: [d.x, d.h + 0.05 * d.s, gap / 2], r: 0 }).mesh())
        }
      }
      this.wall(h)
      if (foot.parts.length) h.add(foot.mesh())
      g.add(h)
    }
    const make = (len, place, hole) => raise(walls[walls.push({ len, place, hole, doors: [] }) - 1])
    /** A door that stands in a wall or close to it: the wall opens behind it. */
    const cut = door => {
      door.g.updateWorldMatrix(true, false)
      for (const w of walls) {
        w.h.updateWorldMatrix(true, false)
        const M = w.h.matrixWorld.clone().invert().multiply(door.g.matrixWorld), p = new T.Vector3().setFromMatrixPosition(M), ahead = new T.Vector3(0, 0, 1).transformDirection(M).z, s = M.getMaxScaleOnAxis()
        if (abs(ahead) < 0.96 || p.z > 0.36 || p.z < -t - 0.3 || abs(p.x) > w.len / 2 || abs(p.y) > 0.3) continue
        w.doors.push({ door, s, x: p.x, z: p.z, w: door.w * s, h: door.h * s })
        // Its light comes from the far end of what is behind it.
        if (ahead > 0) {
          const far = max(0.7, (p.z + t + HALL - 0.06) / s)
          door.lamp.position.z = -far
          // The light in the air stays inside the opening, and thin, because people come through it.
          Object.assign(door.lamp.beam, { spread: (0.42 * door.w) / far, less: 0.45 })
        }
        return raise(w)
      }
    }
    // The ceiling is seen but lets the light through.
    const roof = new Model({ color: Kit.shade(wc, 0.1), mat: 'matte' }).box(W0, 0.1, D, { at: [0, H0 + 0.05, 0], r: 0.004, glow: 0.07 }).mesh()
    roof.receiveShadow = false
    g.add(this.wall(roof))
    roof.userData.noShadow = true
    const sides = o.sides ?? 'left right'
    make(W0, h => h.position.set(0, 0, -D / 2), win?.side === 'back' ? win : null)
    if (sides.includes('left')) make(D, h => (h.position.set(-W0 / 2, 0, 0), (h.rotation.y = PI / 2)), win?.side === 'left' ? win : null)
    if (sides.includes('right')) make(D, h => (h.position.set(W0 / 2, 0, 0), (h.rotation.y = -PI / 2)), win?.side === 'right' ? win : null)
    ;(this.rooms ??= []).push(cut)
    for (const d of this.doors ?? []) cut(d)
    return g
  }

  /** Blocks of a city in the distance, windows lit. Keeps "clear" metres free around its middle. */
  S_.city = function (o = {}) {
    const g = this.group(o)
    const r = Kit.random(o.seed ?? 21)
    const list = []
    const clear = o.clear ?? 16, far = o.far ?? 75, n = o.count ?? 90
    for (let k = 0; k < n; k++) {
      const a = r() * PI * 2, d = clear + 4 + (far - clear) * r() ** 0.8
      const w = 4 + r() * 6, dd = 4 + r() * 6, h = (o.height ?? 12) * (0.45 + r() * 1.5) * (0.6 + 0.7 * (d / far))
      const x = round_(sin(a) * d), z = round_(cos(a) * d), turn = r() > 0.5, hat = r() > 0.5
      if (o.road && abs(x) < o.road) continue
      list.push({ x, z, w: turn ? dd : w, d: turn ? w : dd, h, hat })
    }
    const mat = groundMat('windows', { color: o.color ?? `#${mix('ground', 'second', 0.35).getHexString()}`, glow: o.glow ?? '#ffbf73', lit: o.lit ?? 0.34, seed: o.seed ?? 3 })
    this.later.push(path => {
      // No building where the camera flies, or between it and what it looks at.
      g.updateWorldMatrix(true, false)
      const inv = g.matrixWorld.clone().invert()
      const seen = path.map(([a, b]) => [a.clone().applyMatrix4(inv), b.clone().applyMatrix4(inv)])
      const ray = new T.Ray(), hit = new T.Vector3()
      const m = new Model()
      for (const q of list) {
        const box = new T.Box3(new T.Vector3(q.x - q.w / 2 - 1.5, 0, q.z - q.d / 2 - 1.5), new T.Vector3(q.x + q.w / 2 + 1.5, q.h + 1, q.z + q.d / 2 + 1.5))
        const inWay = seen.some(([a, b]) => {
          if (box.containsPoint(a)) return true
          ray.origin.copy(a)
          ray.direction.copy(b).sub(a).normalize()
          return !!ray.intersectBox(box, hit) && hit.distanceTo(a) < a.distanceTo(b)
        })
        if (inWay) continue
        m.add(boxGeo(q.w, q.h, q.d, 0.05, 1), { at: [q.x, q.h / 2, q.z] })
        if (q.hat) m.add(boxGeo(q.w * 0.4, 1.4, q.d * 0.3, 0.05, 1), { at: [q.x, q.h + 0.6, q.z] })
      }
      if (!m.parts.length) return
      const mesh = m.mesh()
      mesh.material = mat
      g.add(mesh)
    })
    g.lit = o.lit ?? 0.34
    this.tick(() => (mat.userData.own.uPar.value.w = g.lit))
    return g
  }
  const round_ = x => Math.round(x * 2) / 2

  S_.streetlamp = function (o = {}) {
    const g = this.group(o)
    const h = o.h ?? 4.2
    const m = new Model({ color: '#2a2e35', mat: 'metal' })
    m.cyl(0.11, 0.3, { at: [0, 0.15, 0], r2: 0.08 }).tube([[0, 0.2, 0], [0, h * 0.6, 0], [0, h, 0], [0, h + 0.32, 0.2], [0, h + 0.42, 0.62], [0, h + 0.4, 0.95]], u => 0.052 - 0.02 * u, { n: 12, steps: 40 })
    m.slab([[-0.12, -0.26], [0.12, -0.26], [0.09, 0.26], [-0.09, 0.26]], 0.07, { at: [0, h + 0.38, 1.12], rot: [-90, 0, 0], round: 0.05, bevel: 0.02 })
    g.add(m.mesh())
    const b = shine(boxGeo(0.16, 0.02, 0.38, 0.01).translate(0, h + 0.338, 1.12), o.light ?? '#ffc27a', 1)
    g.add(b)
    const l = this.lamp({ at: [0, h + 0.3, 1.12], to: [0, 0, 1.2], color: o.light ?? '#ffb76b', angle: 47, power: 0, reach: 9, in: g, beam: o.beam ?? 0.3, weight: 1.2 })
    g.power = o.power ?? 1
    this.tick(() => {
      b.set(0.1 + 9 * g.power)
      l.power = 2.6 * g.power
    })
    return g
  }

  S_.tree = function (o = {}) {
    const r = Kit.random(o.seed ?? 7)
    const m = new Model()
    const h = o.h ?? 3.4
    const kind = o.kind ?? 'round'
    const leaf = o.color ?? 'leaf'
    if (kind === 'pine') {
      m.cyl(0.11, h * 0.3, { at: [0, h * 0.15, 0], r2: 0.09, color: 'darkwood', mat: 'wood' })
      for (let k = 0; k < 4; k++) {
        const f = k / 4, R = h * 0.27 * (1 - f * 0.72)
        m.lathe([[0, 0], [R * 0.9, -0.05], [R, 0.02], [R * 0.72, h * 0.12], [R * 0.3, h * 0.26], [0.02, h * 0.34], [0, h * 0.345]], { at: [0, h * (0.22 + f * 0.56), 0], rot: [(r() - 0.5) * 4, r() * 90, (r() - 0.5) * 4], color: Kit.shade(leaf, -0.18 + f * 0.16), mat: 'leaf' })
      }
    } else {
      m.tube([[0, 0, 0], [0.03, h * 0.25, 0.02], [-0.02, h * 0.45, 0], [0.04, h * 0.62, 0]], u => 0.12 * (1 - 0.55 * u), { color: 'darkwood', mat: 'wood', n: 12 })
      for (const [x, z] of [[0.45, 0.1], [-0.4, 0.25], [0.05, -0.45]]) m.tube([[0, h * 0.42, 0], [x * 0.6, h * 0.56, z * 0.6], [x * 1.2, h * 0.72, z * 1.2]], u => 0.055 * (1 - 0.6 * u), { color: 'darkwood', mat: 'wood', n: 10 })
      if (kind !== 'bare')
        for (let k = 0; k < 13; k++) {
          const a = k * 2.4, d = h * 0.2 * sqrt((k + 0.4) / 13) * 1.35, y = h * (0.66 + 0.24 * r()) - d * 0.18
          m.ball(h * (0.115 + r() * 0.055), { at: [cos(a) * d, y, sin(a) * d], size: [1, 0.86, 1], color: Kit.shade(leaf, (r() - 0.55) * 0.35), mat: 'leaf', detail: 0.7 })
        }
    }
    return this.wall(this.thing(m, o), true)
  }
  S_.plant = function (o = {}) {
    const m = new Model()
    m.lathe([[0, 0], [0.11, 0], [0.12, 0.01], [0.155, 0.27], [0.165, 0.28], [0.165, 0.31], [0.15, 0.31], [0.145, 0.27], [0, 0.26]], { color: o.pot ?? 'cream', mat: 'ceramic' })
    const r = Kit.random(o.seed ?? 4)
    for (let k = 0; k < 11; k++) {
      const a = k * 2.4, l = 0.4 + r() * 0.35, b = 0.2 + 0.25 * (k / 11)
      const tip = [cos(a) * b, 0.28 + l, sin(a) * b]
      m.tube([[cos(a) * 0.03, 0.26, sin(a) * 0.03], [cos(a) * b * 0.4, 0.28 + l * 0.6, sin(a) * b * 0.4], tip], 0.007, { color: '#3d6a42', n: 6 })
      m.ball(0.11, { at: [cos(a) * b * 1.2, 0.27 + l, sin(a) * b * 1.2], size: [0.55, 0.1, 1.15], rot: [28, (PI / 2 - a) / DEG, 0], color: Kit.shade(o.color ?? 'leaf', (r() - 0.6) * 0.3), mat: 'leaf', detail: 0.5 })
    }
    return this.thing(m, o)
  }

  S_.bed = function (o = {}) {
    // The head end is at -z. A person lies on it at the same spot with y = bed.top.
    const w = o.w ?? 1.5, l = 2.1
    const g = this.group(o)
    const m = new Model()
    const wood = o.wood ?? 'darkwood'
    m.box(w + 0.1, 0.2, l + 0.06, { at: [0, 0.2, 0], r: 0.04, color: wood, mat: 'wood' })
    m.box(w + 0.14, 0.95, 0.09, { at: [0, 0.55, -l / 2 - 0.05], r: 0.045, color: wood, mat: 'wood' })
    for (const x of [-1, 1]) for (const z of [-1, 1]) m.cyl(0.035, 0.12, { at: [x * (w / 2 - 0.08), 0.06, z * (l / 2 - 0.1)], color: wood, mat: 'wood' })
    m.box(w, 0.22, l, { at: [0, 0.4, 0], r: 0.075, color: o.sheet ?? '#ddd8ce', mat: 'linen' })
    // One pillow as wide as the bed, so that a head finds it wherever somebody lies.
    if (o.pillows !== false) m.add(pillowGeo(w * (w > 1.2 ? 0.86 : 0.74), 0.15, 0.42), { at: [0, 0.575, -l / 2 + 0.3], rot: [8, 0, 0], color: o.pillow ?? '#efebe2', mat: 'linen' })
    g.add(m.mesh())
    if (o.blanket !== false) {
      const N = 48, M = 40, end = l / 2 + 0.04
      const q = new T.BufferGeometry(), idx = []
      for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i; idx.push(a, a + N + 1, a + 1, a + 1, a + N + 1, a + N + 2) }
      q.setAttribute('position', new T.Float32BufferAttribute(new Float32Array((N + 1) * (M + 1) * 3), 3))
      q.setIndex(idx)
      // For everybody who has to do with it (see cover). up: how far they lift it, mid: where across the bed they lie, hips:
      // where along it, off: how far it is thrown back to the feet. What it does at a spot goes by who is nearest.
      const lay = (P, all) => {
        let k = 0
        for (let j = 0; j <= M; j++)
          for (let i = 0; i <= N; i++) {
            const u = (i / N) * 2 - 1, v = j / M
            const half = w / 2 + 0.02
            const run = u * (half + 0.24)
            const over = max(0, abs(run) - half)
            const x = Math.sign(run) * min(abs(run), half + 0.012 + over * 0.06)
            let sum = 0, off = 0, L = all.length ? 0 : l * 0.66
            for (const c of all) { const n = 1 / ((run - c.mid) ** 2 + 0.01); sum += n; off += n * c.off; L += n * lerp(lerp(l * 0.66, end - (c.hips - 0.27), c.up), 0.32, c.off) }
            if (sum) (off /= sum), (L /= sum)
            const z = end - L * (1 - v) + (over ? 0.012 * sin(v * 26) : 0)
            let body = 0.03 * exp(-(abs(run / 0.315) ** 3)) * smooth(1, 0.93, v)
            for (const { up, mid, hips, knee, at, off: o } of all) {
              const feet = 0.1 * exp(-(((z - hips - 0.86) / 0.13) ** 2))
              body = max(body, (0.03 + up * (0.27 + 0.03 * cos((z - hips) * 9) + feet)) * exp(-(abs((run - mid) / 0.315) ** 3)) * smooth(1, 0.93, v) + knee * max(up, 1 - o) * exp(-(((z - hips - at) / 0.27) ** 2) - ((run - mid) / 0.27) ** 4))
            }
            const fold = 0.012 * sin(run * 17 + v * 9) * (0.5 + 0.5 * sin(v * 13 + run * 4)) + 0.008 * sin(v * 31 + run * 3)
            const y = 0.545 + body + off * (0.07 + 0.03 * sin(v * 15 + run * 2)) * smooth(0, 0.15, v) * smooth(half, half - 0.2, abs(run)) + fold - over * 1.02 - 0.03 * smooth(half - 0.12, half, abs(run)) + (v < 0.05 ? 0.018 : 0)
            P.setXYZ(k++, x, max(0.16, y), z)
          }
      }
      lay(q.attributes.position, [])
      q.computeVertexNormals()
      const m = new Model({ color: o.blanket ?? 'second', mat: 'linen' }).add(q).mesh({ two: true })
      g.add(m)
      let was = ''
      this.tick(t => {
        // Whoever lies in the bed is under the blanket.
        let all = []
        for (const p of this.people) {
          const c = p.cover(g, t)
          if (c) all.push(c)
          // The shoes would come through the blanket.
          p.feet.forEach(f => (f.visible = !this.beds.some(b => { const q = b.bed.blanket && p.cover(b, t); return q && q.up > 0.75 && q.off < 0.35 })))
        }
        // Where somebody lay who is up again, the next one finds it thrown back.
        all = all.filter(c => {
          const next = c.up < 0.01 && c.x === 9 && all.find(q => q !== c && abs(q.mid - c.mid) < 0.35 && (q.x !== 9 || q.up > 0.01))
          if (next && next.x !== 9) next.off = max(next.off, 1 - smooth(0.88, 1.2, next.x))
          return !next
        })
        const key = JSON.stringify(all)
        if (key === was) return
        was = key
        lay(m.geometry.attributes.position, all)
        m.geometry.attributes.position.needsUpdate = true
        m.geometry.computeVertexNormals()
      })
    }
    g.top = 0.52
    g.bed = { w, l, top: 0.52, pillows: o.pillows !== false, blanket: o.blanket !== false }
    ;(this.beds ??= []).push(g)
    return g
  }
  function pillowGeo(w, h, d) {
    const s = new T.SphereGeometry(1, 40, 24)
    const p = s.attributes.position
    const sq = (x, e) => Math.sign(x) * abs(x) ** e
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i)
      const X_ = sq(x, 0.45), Z_ = sq(z, 0.45)
      p.setXYZ(i, (X_ * w) / 2, ((y * h) / 2) * (1 - 0.45 * abs(X_ * Z_) ** 3) , (Z_ * d) / 2)
    }
    return soften(s, 80)
  }
  S_.pillow = function (o = {}) { return this.thing(new Model().add(pillowGeo(o.w ?? 0.6, 0.16, 0.42), { at: [0, 0.08, 0], color: o.color ?? '#efebe2', mat: 'linen' }), o) }

  S_.table = function (o = {}) {
    const w = o.w ?? 1.3, d = o.d ?? 0.7, h = o.h ?? 0.75
    const c = o.color ?? 'wood', mat = o.mat ?? 'wood'
    const m = new Model({ color: c, mat })
    const kind = o.kind ?? 'table'
    if (kind === 'round') m.cyl(w / 2, 0.045, { at: [0, h - 0.022, 0], bevel: 0.015 }).cyl(0.035, h - 0.06, { at: [0, h / 2, 0], color: '#26282d', mat: 'metal' }).cyl(0.24, 0.03, { at: [0, 0.016, 0], color: '#26282d', mat: 'metal' })
    else if (kind === 'counter') m.box(w, 0.05, d, { at: [0, h - 0.025, 0], r: 0.015, color: o.topColor ?? 'cream', mat: 'ceramic' }).box(w - 0.06, h - 0.05, d - 0.08, { at: [0, (h - 0.05) / 2, 0], r: 0.015 }).box(w - 0.02, 0.07, d - 0.04, { at: [0, 0.035, 0], color: '#1e2024' })
    else {
      m.box(w, 0.045, d, { at: [0, h - 0.022, 0], r: 0.014 })
      for (const x of [-1, 1]) for (const z of [-1, 1]) m.cyl(0.024, h - 0.04, { at: [x * (w / 2 - 0.07), (h - 0.04) / 2, z * (d / 2 - 0.07)], r2: 0.03 })
      if (kind === 'desk') m.box(0.4, 0.42, d - 0.1, { at: [w / 2 - 0.26, h - 0.27, 0], r: 0.015 }).box(0.36, 0.17, 0.02, { at: [w / 2 - 0.26, h - 0.17, d / 2 - 0.045], r: 0.01, color: Kit.shade(c, 0.12) }).box(0.36, 0.17, 0.02, { at: [w / 2 - 0.26, h - 0.36, d / 2 - 0.045], r: 0.01, color: Kit.shade(c, 0.12) })
    }
    const g = this.thing(m, o)
    g.top = h
    return g
  }
  /** A seat with a back: whoever sits down on it looks to its front. */
  Stage.prototype.seat = function (m, o) { const g = this.thing(m, o); g.userData.front = true; return g }
  S_.chair = function (o = {}) {
    const m = new Model({ color: o.color ?? 'wood', mat: o.mat ?? 'wood' })
    m.box(0.44, 0.045, 0.43, { at: [0, 0.375, 0], r: 0.02 }).box(0.42, 0.05, 0.4, { at: [0, 0.405, 0], r: 0.024, color: o.cushion ?? 'second', mat: 'linen' })
    for (const x of [-1, 1]) m.cyl(0.018, 0.37, { at: [x * 0.18, 0.185, 0.17] }).tube([[x * 0.18, 0, -0.19], [x * 0.18, 0.4, -0.18], [x * 0.17, 0.86, -0.25]], 0.018, { n: 10 })
    m.box(0.36, 0.16, 0.025, { at: [0, 0.76, -0.235], r: 0.012, rot: [-9, 0, 0] }).box(0.36, 0.06, 0.022, { at: [0, 0.58, -0.21], r: 0.01, rot: [-9, 0, 0] })
    return this.seat(m, o)
  }
  S_.stool = function (o = {}) {
    const h = o.h ?? 0.7
    const m = new Model({ color: o.color ?? 'wood', mat: 'wood' }).cyl(0.17, 0.05, { at: [0, h, 0], bevel: 0.02 })
    for (let k = 0; k < 4; k++) m.tube([[cos(k * PI / 2 + 0.78) * 0.1, h, sin(k * PI / 2 + 0.78) * 0.1], [cos(k * PI / 2 + 0.78) * 0.19, 0, sin(k * PI / 2 + 0.78) * 0.19]], 0.014, { color: '#26282d', mat: 'metal', n: 8 })
    m.ring(0.15, 0.009, { at: [0, h * 0.35, 0], rot: [90, 0, 0], color: '#26282d', mat: 'metal' })
    return this.thing(m, o)
  }
  S_.sofa = function (o = {}) {
    const w = o.w ?? 1.9
    const c = o.color ?? 'second'
    const m = new Model({ color: c, mat: 'linen' })
    m.box(w, 0.24, 0.86, { at: [0, 0.2, 0], r: 0.08 }).box(w, 0.5, 0.24, { at: [0, 0.56, -0.33], r: 0.1, rot: [-8, 0, 0] })
    const n = w > 1.4 ? 2 : 1, cw = (w - 0.4) / n
    for (let k = 0; k < n; k++) m.box(cw - 0.01, 0.17, 0.6, { at: [(k - (n - 1) / 2) * cw, 0.345, 0.09], r: 0.07, color: Kit.shade(c, 0.08) })
    for (const x of [-1, 1]) m.box(0.2, 0.34, 0.84, { at: [x * (w / 2 - 0.08), 0.42, 0], r: 0.09 }).cyl(0.025, 0.12, { at: [x * (w / 2 - 0.12), 0.05, 0.32], color: 'darkwood' })
    return this.seat(m, o)
  }
  S_.bench = function (o = {}) {
    const m = new Model({ color: '#22242a', mat: 'leather' })
    if (o.kind === 'park') {
      m.o = { color: 'wood', mat: 'wood' }
      for (let k = 0; k < 4; k++) m.box(1.6, 0.03, 0.09, { at: [0, 0.405, -0.17 + k * 0.105], r: 0.012 })
      for (let k = 0; k < 3; k++) m.box(1.6, 0.09, 0.03, { at: [0, 0.54 + k * 0.12, -0.25 - k * 0.025], r: 0.012, rot: [-10, 0, 0] })
      for (const x of [-0.65, 0.65]) m.tube([[x, 0, 0.17], [x, 0.36, 0.165], [x, 0.378, 0.12], [x, 0.378, -0.18], [x, 0.42, -0.235], [x, 0.82, -0.32]], 0.018, { color: '#25282e', mat: 'metal' }).tube([[x, 0.37, -0.18], [x, 0, -0.26]], 0.022, { color: '#25282e', mat: 'metal' })
    } else {
      m.box(0.32, 0.09, 1.25, { at: [0, 0.44, 0], r: 0.04, color: o.color ?? '#2a2c33' })
      // The foot in front is narrow: whoever lies here has a shoe on either side of it.
      for (const z of [-0.45, 0.45]) m.box(0.06, 0.36, 0.06, { at: [0, 0.2, z], color: 'iron', mat: 'metal' }).box(z < 0 ? 0.5 : 0.28, 0.05, 0.07, { at: [0, 0.03, z], color: 'iron', mat: 'metal' })
      m.box(0.06, 0.06, 0.95, { at: [0, 0.32, 0], color: 'iron', mat: 'metal' })
    }
    return o.kind === 'park' ? this.seat(m, o) : this.thing(m, o)
  }

  const plateGeo = (m, x, R, c, w = 0.045) => m.lathe([[0.03, -w / 2], [R * 0.45, -w / 2], [R * 0.5, -w * 0.32], [R * 0.82, -w * 0.32], [R * 0.86, -w / 2], [R * 0.97, -w / 2], [R, -w * 0.3], [R, w * 0.3], [R * 0.97, w / 2], [R * 0.86, w / 2], [R * 0.82, w * 0.32], [R * 0.5, w * 0.32], [R * 0.45, w / 2], [0.03, w / 2]], { at: [x, 0, 0], rot: [0, 0, 90], color: c, mat: 'rubber', n: 56 })
  /** Lies along x, its middle is at "at". Hands go at bar.L and bar.R. */
  S_.barbell = function (o = {}) {
    const m = new Model({ color: 'steel', mat: 'metal' })
    const L = 1.9
    m.cyl(0.014, L, { rot: [0, 0, 90], bevel: 0.003, n: 18 })
    for (const s of [-1, 1]) {
      m.cyl(0.024, 0.36, { at: [s * 0.77, 0, 0], rot: [0, 0, 90], bevel: 0.004, n: 24 }).cyl(0.036, 0.025, { at: [s * 0.58, 0, 0], rot: [0, 0, 90], n: 24 })
      const list = o.plates ?? [[0.225, 'black'], [0.17, 'accent']]
      let x = 0.622
      for (const [R, c] of list) (plateGeo(m, s * x, R, c), (x += 0.055))
      m.cyl(0.034, 0.03, { at: [s * x, 0, 0], rot: [0, 0, 90], color: 'iron', n: 20 })
      m.cyl(0.0155, 0.24, { at: [s * 0.3, 0, 0], rot: [0, 0, 90], color: '#55595f', bevel: 0.002, n: 18 })
    }
    const g = this.thing(m, o)
    for (const [k, s] of [['L', 1], ['R', -1]]) {
      g[k] = new T.Group()
      g[k].position.set(s * (o.grip ?? 0.28), 0, 0)
      g.add(g[k])
    }
    return g
  }
  const dumbbellModel = (o = {}) => {
    const m = Object.assign(new Model({ color: 'steel', mat: 'metal' }), { isGrip: true })
    m.lathe([[0, -0.066], [0.0145, -0.065], [0.0155, -0.04], [0.0175, 0], [0.0155, 0.04], [0.0145, 0.065], [0, 0.066]], { rot: [0, 0, 90], n: 24 })
    for (const s of [-1, 1]) {
      const hex = Array.from({ length: 6 }, (_, k) => [0.052 * cos((k / 6) * PI * 2), 0.052 * sin((k / 6) * PI * 2)])
      m.slab(hex, 0.075, { at: [s * 0.1, 0, 0], rot: [0, 90, 0], round: 0.012, bevel: 0.01, color: o.color ?? '#23252b', mat: 'rubber' })
      m.cyl(0.03, 0.006, { at: [s * 0.139, 0, 0], rot: [0, 0, 90], color: o.mark ?? 'accent', mat: 'plastic', n: 24 })
    }
    return m
  }
  S_.dumbbell = function (o = {}) { return Object.assign(this.thing(dumbbellModel(o), o), { isGrip: true }) }
  S_.kettlebell = function (o = {}) {
    return this.thing(new Model({ color: o.color ?? '#26282e', mat: 'rubber' }).ball(0.105, { at: [0, 0.1, 0], size: [1, 0.94, 1] }).cyl(0.075, 0.02, { at: [0, 0.01, 0] }).tube([[-0.05, 0.165, 0], [-0.068, 0.24, 0], [-0.03, 0.29, 0], [0.03, 0.29, 0], [0.068, 0.24, 0], [0.05, 0.165, 0]], 0.0165).ring(0.108, 0.007, { at: [0, 0.1, 0], rot: [90, 0, 0], color: 'accent' }), o)
  }
  /** A rack with weights: fills the back of a gym. */
  S_.gymrack = function (o = {}) {
    const w = o.w ?? 2.2
    const m = new Model({ color: '#24272d', mat: 'metal' })
    for (const x of [-1, 1]) m.box(0.07, 1.05, 0.07, { at: [(x * w) / 2, 0.52, 0], r: 0.012 }).box(0.07, 0.06, 0.6, { at: [(x * w) / 2, 0.03, 0], r: 0.012 })
    for (const [y, z] of [[0.32, 0.1], [0.66, 0.02], [0.98, -0.06]]) {
      m.box(w, 0.035, 0.24, { at: [0, y, z], rot: [14, 0, 0], r: 0.01 })
      const n = floor(w / 0.3)
      for (let k = 0; k < n; k++) {
        const x = ((k + 0.5) / n - 0.5) * (w - 0.1), s = 0.8 + 0.5 * (k / n)
        for (const q of [-1, 1]) m.slab(Array.from({ length: 6 }, (_, i) => [0.052 * s * cos((i / 6) * PI * 2), 0.052 * s * sin((i / 6) * PI * 2)]), 0.07 * s, { at: [x, y + 0.07 * s, z + q * 0.075], rot: [0, 0, 0], round: 0.012, bevel: 0.009, color: '#1c1e23', mat: 'rubber' })
        m.cyl(0.014, 0.13, { at: [x, y + 0.07 * s, z], rot: [90, 0, 0], color: 'steel', n: 14 })
      }
    }
    return this.thing(m, o)
  }
  /** Two posts and a bar holder to lift from. */
  S_.powerrack = function (o = {}) {
    const m = new Model({ color: o.color ?? '#2a2d34', mat: 'metal' })
    for (const x of [-0.58, 0.58]) {
      for (const z of [-0.5, 0.5]) m.box(0.07, 2.25, 0.07, { at: [x, 1.12, z], r: 0.01 })
      m.box(0.07, 0.07, 1.3, { at: [x, 0.035, 0], r: 0.01 }).box(0.07, 0.07, 1.0, { at: [x, 2.22, 0], r: 0.01 }).box(0.05, 0.05, 0.14, { at: [x, 1.36, 0.58], r: 0.01, color: 'accent' })
    }
    for (const z of [-0.5, 0.5]) m.box(1.2, 0.07, 0.07, { at: [0, 2.22, z], r: 0.01 })
    return this.thing(m, o)
  }

  S_.cup = function (o = {}) {
    const m = new Model()
    const kind = o.kind ?? 'mug'
    if (kind === 'paper') {
      m.lathe([[0, 0], [0.029, 0], [0.03, 0.003], [0.041, 0.105], [0, 0.105]], { color: o.color ?? 'paper', mat: 'paper' })
      m.lathe([[0.0335, 0.032], [0.0342, 0.032], [0.0392, 0.08], [0.0385, 0.08]], { color: o.band ?? 'accent', mat: 'paper' })
      m.lathe([[0.0425, 0.102], [0.0435, 0.106], [0.0425, 0.111], [0.038, 0.113], [0.0365, 0.121], [0, 0.121]], { color: '#efece6', mat: 'plastic' })
    } else {
      m.lathe([[0, 0], [0.033, 0], [0.038, 0.004], [0.041, 0.02], [0.0415, 0.09], [0.0405, 0.093], [0.0385, 0.09], [0.0375, 0.02], [0, 0.012]], { color: o.color ?? 'accent', mat: 'ceramic' })
      m.cyl(0.038, 0.004, { at: [0, 0.079, 0], color: '#3a2115', mat: 'gloss', bevel: 0.001 })
      m.tube([[0.039, 0.075, 0], [0.066, 0.075, 0], [0.071, 0.048, 0], [0.058, 0.024, 0], [0.039, 0.022, 0]], 0.0062, { color: o.color ?? 'accent', mat: 'ceramic', n: 14 })
      if (o.saucer) m.lathe([[0, -0.012], [0.04, -0.012], [0.075, -0.001], [0.076, 0.002], [0.04, -0.005], [0, -0.005]], { color: o.color ?? 'accent', mat: 'ceramic' })
    }
    const g = this.thing(m, o)
    if (o.steam !== false) this.steam({ at: [0, kind === 'paper' ? 0.12 : 0.085, 0], in: g })
    return g
  }
  S_.steam = function (o = {}) {
    const g = this.group(o)
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      uniforms: { uTime: U.uTime, uSky: { value: g_rim }, uP: { value: o.power ?? 1 } },
      vertexShader: 'uniform float uTime; varying vec2 vUv; void main(){ vUv=uv; vec3 p=position; vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.); vec3 up=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz); float s=length((modelMatrix*vec4(1.,0.,0.,0.)).xyz); vec3 r=normalize(cross(up,vec3(0.,0.,1.))); float h=uv.y; float w=sin(h*7.-uTime*1.7)*.018*h+sin(h*12.-uTime*2.6)*.007*h; c.xyz+=up*h*.2*s+r*((uv.x-.5)*(.035+.07*h)+w)*s; gl_Position=projectionMatrix*c; }',
      fragmentShader: `varying vec2 vUv; uniform float uTime,uP; uniform vec3 uSky; ${NOISE} void main(){ float e=smoothstep(.5,.0,abs(vUv.x-.5)); float n=fbm(vec3(vUv.x*3.,vUv.y*3.5-uTime*.75,2.)); float a=e*smoothstep(.0,.12,vUv.y)*smoothstep(1.,.35,vUv.y)*smoothstep(.36,.75,n); gl_FragColor=vec4(uSky*a*uP*.34,1.); }`,
    })
    const p = new T.Mesh(new T.PlaneGeometry(1, 1, 8, 24), m)
    p.frustumCulled = false
    p.renderOrder = 6
    g.add(p)
    return g
  }
  const g_rim = new T.Color('#c9d6ea')

  S_.book = function (o = {}) {
    const g = this.group(o)
    const c = o.color ?? 'accent'
    const w = 0.15, h = 0.21, t = 0.014
    // Two halves on a hinge: the right one lies still, the left one folds over it.
    const half = s => {
      const m = new Model()
      const rings = []
      for (let k = 0; k <= 12; k++) {
        const x = (k / 12) * (w - 0.006), y = t - 0.002 + 0.007 * sin((k / 12) * PI) * (1 - k / 14)
        rings.push([[s * x, 0.003, -h / 2 + 0.005], [s * x, y, -h / 2 + 0.005], [s * x, y, h / 2 - 0.005], [s * x, 0.003, h / 2 - 0.005]])
      }
      m.add(soften(loftGeo(s > 0 ? rings : rings.map(r => [...r].reverse())), 35), { color: 'paper', mat: 'paper' })
      m.box(w + 0.004, 0.0035, h + 0.006, { at: [(s * w) / 2, 0.0017, 0], color: c, mat: 'fabric', r: 0.0012 })
      m.box(w * 0.5, 0.0008, 0.008, { at: [(s * w) / 2, -0.0003, -h * 0.2], color: 'cream', r: 0 })
      for (let k = 0; k < 9; k++) m.box(w * 0.66 * (k === 8 ? 0.5 : 1), 0.0006, 0.0035, { at: [s * w * (k === 8 ? 0.36 : 0.44), t + 0.0045, -h * 0.36 + k * 0.017], color: '#8f887a', r: 0 })
      return m.mesh()
    }
    const left = new T.Group()
    left.add(half(-1))
    g.add(half(1), left)
    left.position.y = t + 0.006
    g.open = o.open === true ? 1 : (o.open ?? 0)
    this.tick(() => {
      left.rotation.z = -(1 - g.open) * PI
      left.position.y = (t * 2 + 0.008) * (1 - smooth(0.5, 1, g.open))
    })
    return g
  }

  /** A lamp to stand on a table ('table'), on the floor ('floor') or hang from above ('pendant', at = the shade). */
  // ---- small things that go from hand to hand. `grip` says where a hand holds them.
  S_.bag = function (o = {}) {
    // kind: 'gym' (a duffel) or 'shopping' (paper, with cords). Both hang from their handles.
    const m = new Model(), c = o.color ?? 'second', kind = o.kind ?? 'gym'
    let top
    if (kind === 'shopping') {
      const w = 0.27, h = 0.33, d = 0.11
      const ring = (y, k, e = 0) => { const a = (w / 2) * k, b = (d / 2) * k; return [[-a, y, -b], [0, y, -b - e], [a, y, -b], [a - e, y, 0], [a, y, b], [0, y, b + e], [-a, y, b], [-a + e, y, 0]].reverse() }
      m.loft([ring(0, 0.97), ring(0.004, 1), ring(h * 0.5, 1, 0.006), ring(h, 1.02, 0.01), ring(h, 0.985, 0.01), ring(h * 0.6, 0.98, 0.004), ring(h * 0.58, 0.02)], { color: c === 'second' ? 'paper' : c, mat: 'paper' })
      m.ball(0.05, { at: [0.06, h * 0.9, 0], color: '#f4f1ea', mat: 'paper', size: [1.2, 1, 0.7] }).ball(0.045, { at: [-0.05, h * 0.92, 0.005], color: '#f4f1ea', mat: 'paper', size: [1.1, 1, 0.7] })
      top = h + 0.105
      for (const z of [-1, 1]) m.tube([[-0.062, h - 0.03, z * 0.056], [-0.06, h + 0.04, z * 0.04], [-0.04, top - 0.008, z * 0.0045], [0, top, z * 0.0045], [0.04, top - 0.008, z * 0.0045], [0.06, h + 0.04, z * 0.04], [0.062, h - 0.03, z * 0.056]], 0.0042, { color: 'darkwood', mat: 'linen', n: 10, steps: 40 })
    } else {
      const L = 0.23, r = 0.115
      const body = []
      for (let k = 0; k <= 14; k++) {
        const u = (k / 14) * 2 - 1, q = (1 - abs(u) ** 7) ** 0.42, R = max(0.012, r * q)
        body.push(Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * PI * 2, y = sin(a) * R * 0.98; return [u * L, max(-r * 0.86, y) + r * 0.86, -cos(a) * R * 1.03] }))
      }
      m.loft(body, { color: c, mat: 'linen' })
      for (const x of [-0.125, 0.125]) m.add(loftGeo([-0.017, -0.0165, 0.0165, 0.017].map((dx, j) => Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * PI * 2, R = r * (j === 0 || j === 3 ? 1.004 : 1.03); return [x + dx, max(-r * 0.875, sin(a) * R * 0.98) + r * 0.86, -cos(a) * R * 1.03] }))), { color: Kit.shade(c, -0.2), mat: 'linen' })
      m.tube([[-L * 0.8, r * 1.84, 0], [0, r * 1.862, 0], [L * 0.8, r * 1.84, 0]], 0.0045, { color: 'black', mat: 'rubber', n: 8 })
      top = r * 1.84 + 0.12
      for (const z of [-1, 1]) m.tube([[-0.125, r * 1.35, z * 0.105], [-0.122, r * 1.8, z * 0.066], [-0.085, top - 0.022, z * 0.011], [-0.04, top, z * 0.007], [0.04, top, z * 0.007], [0.085, top - 0.022, z * 0.011], [0.122, r * 1.8, z * 0.066], [0.125, r * 1.35, z * 0.105]], 0.0085, { color: Kit.shade(c, -0.2), mat: 'linen', n: 12, steps: 52 })
      m.cyl(0.0165, 0.1, { at: [0, top, 0], rot: [0, 0, 90], color: Kit.shade(c, -0.32), mat: 'leather' })
    }
    return Object.assign(this.thing(m, o), { grip: { kind: 'hang', at: [0, top, 0], along: 'x' } })
  }
  S_.bottle = function (o = {}) {
    const m = new Model(), c = o.color ?? 'second'
    m.lathe([[0, 0], [0.029, 0], [0.033, 0.004], [0.034, 0.012], [0.034, 0.15], [0.032, 0.165], [0.02, 0.184], [0.0165, 0.19], [0.0165, 0.2], [0, 0.2]], { color: c, mat: o.mat ?? 'metal' })
    m.lathe([[0.0342, 0.05], [0.0349, 0.0505], [0.0349, 0.105], [0.0342, 0.1055]], { color: o.band ?? 'paper', mat: 'paper' })
    m.lathe([[0.0195, 0.192], [0.021, 0.194], [0.021, 0.216], [0.018, 0.22], [0, 0.22]], { color: 'black', mat: 'plastic' })
    return this.thing(m, o)
  }
  S_.glass = function (o = {}) {
    // A tumbler with something in it.
    const m = new Model()
    m.lathe([[0, 0], [0.03, 0], [0.032, 0.003], [0.0375, 0.108], [0.0358, 0.109], [0.0345, 0.1], [0.0338, 0.09]], { color: '#cfdde4', mat: 'gloss' })
    m.lathe([[0.0322, 0.012], [0.0363, 0.088], [0, 0.0885]], { color: o.color ?? 'yellow', mat: 'gloss' })
    return this.thing(m, o)
  }
  S_.letter = function (o = {}) {
    // An envelope that stands on its long side; text is the name on it.
    const w = o.w ?? 0.2, h = o.h ?? 0.13
    const g = this.group(o), c = o.color ?? 'cream'
    const m = new Model({ color: c, mat: 'paper' }).box(w, h, 0.0032, { at: [0, h / 2, 0], r: 0.0012 })
    m.slab([[-w / 2 + 0.003, h / 2 - 0.003], [w / 2 - 0.003, h / 2 - 0.003], [0.008, -0.004], [-0.008, -0.004]], 0.0008, { round: 0.004, at: [0, h / 2, -0.0019], color: Kit.shade(c, -0.07) })
    m.cyl(0.0125, 0.003, { at: [0, h * 0.49, -0.0032], rot: [90, 0, 0], color: 'accent', mat: 'gloss' })
    m.box(0.024, 0.029, 0.0006, { at: [w / 2 - 0.021, h - 0.023, 0.0018], color: 'second', mat: 'paper', r: 0.0002 })
    for (let k = 0; k < 3; k++) m.box(w * (k === 2 ? 0.26 : 0.4), 0.0028, 0.0004, { at: [w * (k === 2 ? -0.04 : 0.03), h * (0.5 - k * 0.12), 0.0018], color: 'ink' === c ? 'cream' : '#4a4d57', mat: 'matte', r: 0.0001 })
    g.add(m.mesh())
    return g
  }
  S_.card = function (o = {}) {
    // A bank card, a ticket, a visiting card: { color, w, h }.
    const w = o.w ?? 0.086, h = o.h ?? 0.054, c = o.color ?? 'accent'
    const m = new Model({ color: c, mat: 'plastic' }).slab([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], 0.0014, { round: 0.004, bevel: 0.0004 })
    m.box(0.011, 0.009, 0.0004, { at: [-w * 0.32, h * 0.58, 0.0009], color: 'yellow', mat: 'metal', r: 0.0001 })
    for (let k = 0; k < 2; k++) m.box(w * (k ? 0.32 : 0.6), 0.003, 0.0003, { at: [-w * (k ? 0.22 : 0.08), h * (0.3 - k * 0.14), 0.0009], color: 'cream', mat: 'matte', r: 0.0001 })
    return this.thing(m, o)
  }
  S_.gift = function (o = {}) {
    const w = o.w ?? 0.22, h = o.h ?? 0.16, d = o.d ?? w, c = o.color ?? 'second', b = o.ribbon ?? 'accent'
    const m = new Model({ color: c, mat: 'paper' })
    m.box(w, h * 0.8, d, { at: [0, h * 0.4, 0], r: 0.004 }).box(w + 0.012, h * 0.22, d + 0.012, { at: [0, h * 0.89, 0], r: 0.004, color: Kit.shade(c, 0.06) })
    m.box(0.028, h + 0.002, d + 0.015, { at: [0, h / 2 + 0.001, 0], r: 0.001, color: b, mat: 'gloss' }).box(w + 0.015, h + 0.0024, 0.028, { at: [0, h / 2 + 0.0012, 0], r: 0.001, color: b, mat: 'gloss' })
    for (const s of [-1, 1]) {
      m.tube([[0, h + 0.004, 0], [s * 0.03, h + 0.034, 0.004], [s * 0.062, h + 0.036, 0], [s * 0.066, h + 0.014, -0.004], [s * 0.034, h + 0.006, 0], [0, h + 0.006, 0]], 0.0062, { color: b, mat: 'gloss', n: 10, steps: 40 })
      m.tube([[0, h + 0.006, 0], [s * 0.026, h + 0.007, 0.028], [s * 0.04, h + 0.005, 0.056]], 0.0052, { color: b, mat: 'gloss', n: 8 })
    }
    m.ball(0.011, { at: [0, h + 0.01, 0], color: b, mat: 'gloss' })
    return this.thing(m, o)
  }
  S_.flowers = function (o = {}) {
    // A bunch in paper; colors is a list.
    const r = Kit.random(o.seed ?? 4), m = new Model(), all = o.colors ?? ['accent', '#f1e9dd', 'second']
    const cone = []
    for (const [y, R, wave] of [[0.02, 0.014, 0], [0.06, 0.017, 0], [0.1, 0.018, 0], [0.14, 0.03, 0.02], [0.2, 0.056, 0.05], [0.265, 0.085, 0.1], [0.262, 0.08, 0.1], [0.2, 0.05, 0.05], [0.14, 0.02, 0]])
      cone.push(Array.from({ length: 36 }, (_, i) => { const a = (i / 36) * PI * 2, q = R * (1 + wave * sin(a * 7)); return [cos(a) * q, y + wave * 0.12 * sin(a * 5 + 1), -sin(a) * q] }))
    m.loft(cone, { color: o.paper ?? 'cream', mat: 'paper' })
    m.lathe([[0.0185, 0.082], [0.0202, 0.084], [0.0202, 0.098], [0.0185, 0.1]], { color: 'accent', mat: 'gloss' })
    for (let k = 0; k < 7; k++) { const a = k * 2.4; m.tube([[cos(a) * 0.006, 0, sin(a) * 0.006], [cos(a) * 0.007, 0.06, sin(a) * 0.007], [cos(a) * 0.03, 0.24, sin(a) * 0.03]], 0.0028, { color: 'leaf', mat: 'leaf', n: 7 }) }
    for (let k = 0; k < 15; k++) {
      const a = k * 2.4, d = 0.1 * sqrt((k + 0.3) / 15), y = 0.325 - d * 0.55 + r() * 0.025, s = 0.027 + r() * 0.009, at = [cos(a) * d, y, sin(a) * d]
      const c = all[k % all.length]
      if (k % 4 === 3) { m.ball(0.02, { at: [at[0] * 1.15, at[1] - 0.012, at[2] * 1.15], size: [1, 1.5, 0.6], rot: [20, a * 57, 0], color: 'leaf', mat: 'leaf' }); continue }
      for (let q = 0; q < 6; q++) { const b = (q / 6) * PI * 2 + a; m.ball(s * 0.62, { at: [at[0] + cos(b) * s * 0.62, at[1] - 0.002, at[2] + sin(b) * s * 0.62], size: [1, 0.62, 1], color: Kit.shade(c, (r() - 0.5) * 0.12), mat: 'leaf' }) }
      m.ball(s * 0.5, { at: [at[0], at[1] + s * 0.24, at[2]], color: 'yellow', mat: 'leaf' })
    }
    return Object.assign(this.thing(m, o), { grip: { kind: 'wrap', at: [0, 0.062, 0], along: 'y' } })
  }
  S_.flower = function (o = {}) {
    // One flower on its stalk, for a hand or the hair.
    const m = new Model(), c = o.color ?? 'yellow', n = 9
    m.tube([[0, 0, 0], [0.003, 0.07, 0], [-0.002, 0.13, 0], [0, 0.182, 0]], 0.0026, { color: 'leaf', mat: 'leaf' })
    m.ball(0.013, { at: [0.013, 0.085, 0.002], size: [1.5, 0.5, 0.7], rot: [0, 0, 34], color: 'leaf', mat: 'leaf' })
    for (let k = 0; k < n; k++) { const a = (k / n) * PI * 2; m.ball(0.0155, { at: [cos(a) * 0.021, 0.187 + (k % 2) * 0.0015, sin(a) * 0.021], size: [1.25, 0.34, 0.72], rot: [0, -a / DEG, 14], color: c, mat: 'leaf' }) }
    m.ball(0.0125, { at: [0, 0.19, 0], size: [1, 0.72, 1], color: o.heart ?? (c === 'yellow' ? 'accent' : 'yellow'), mat: 'leaf' })
    return Object.assign(this.thing(m, o), { grip: { kind: 'wrap', at: [0, 0.075, 0], along: 'y' } })
  }
  S_.keyring = function (o = {}) {
    // A ring with two keys and a tag, hanging down.
    const m = new Model({ color: 'steel', mat: 'metal' })
    const ring = Array.from({ length: 25 }, (_, i) => [cos((i / 24) * PI * 2) * 0.0165, 0.094 + sin((i / 24) * PI * 2) * 0.0165, 0])
    m.tube(ring, 0.0017, { n: 8, steps: 48 })
    for (const [x, tip, c] of [[-0.007, 12, 'steel'], [0.007, -10, 'yellow']]) {
      const a = tip * DEG, P = (u, v) => [x + u * cos(a) + v * sin(a), 0.08 - v * cos(a) + u * sin(a)]
      m.slab([P(-0.011, 0), P(0.011, 0), P(0.011, 0.02), P(0.0035, 0.025), P(0.0035, 0.052), P(-0.0035, 0.056), P(-0.0035, 0.025), P(-0.011, 0.02)], 0.0024, { round: 0.003, bevel: 0.0005, at: [0, 0, x * 0.35], color: c })
      for (const v of [0.034, 0.042, 0.049]) { const q = P(0.0052, v); m.box(0.004, 0.0035, 0.0022, { at: [q[0], q[1], x * 0.35], color: c, r: 0.0003 }) }
    }
    m.slab([[-0.012, 0.028], [0.012, 0.028], [0.012, 0.07], [0, 0.079], [-0.012, 0.07]], 0.004, { round: 0.004, bevel: 0.001, at: [0, 0, -0.0055], color: o.color ?? 'accent', mat: 'leather' })
    return Object.assign(this.thing(m, o), { grip: { kind: 'tips', at: [0, 0.1, 0], along: 'z', down: [0, -1, 0] } })
  }
  S_.plate = function (o = {}) {
    // food: 'cake', 'pasta' or none.
    const m = new Model()
    m.lathe([[0, 0], [0.055, 0], [0.06, 0.003], [0.098, 0.013], [0.1, 0.0155], [0.097, 0.0165], [0.06, 0.0075], [0, 0.006]], { color: o.color ?? 'white', mat: 'ceramic' })
    if (o.food === 'cake') m.slab([[-0.035, 0.045], [0.035, 0.045], [0.0, -0.05]], 0.048, { round: 0.005, bevel: 0.0015, rot: [-90, 0, 0], at: [0, 0.0335, 0], color: '#6b3f28', mat: 'fabric' }).slab([[-0.036, 0.046], [0.036, 0.046], [0, -0.052]], 0.01, { round: 0.005, bevel: 0.002, rot: [-90, 0, 0], at: [0, 0.062, 0], color: 'cream', mat: 'plastic' }).ball(0.009, { at: [0, 0.073, 0.02], color: 'red', mat: 'gloss' })
    if (o.food === 'pasta') { const r = Kit.random(3); for (let k = 0; k < 16; k++) { const a = k * 1.7, d = 0.012 + r() * 0.028; m.ring(0.012 + r() * 0.02, 0.0034, { at: [cos(a) * d, 0.012 + r() * 0.022, sin(a) * d], rot: [70 + r() * 40, r() * 360, 0], color: '#ecc878', mat: 'plastic' }) } m.ball(0.02, { at: [0, 0.036, 0], size: [1.4, 0.6, 1.4], color: 'red', mat: 'gloss' }) }
    return Object.assign(this.thing(m, o), { grip: { kind: 'flat', along: 'y', at: [0, 0.009, 0], thin: 0.02, level: true } })
  }
  S_.mic = function (o = {}) {
    const m = new Model()
    m.lathe([[0, 0], [0.011, 0], [0.012, 0.003], [0.0165, 0.14], [0.019, 0.152], [0, 0.153]], { color: o.color ?? 'black', mat: 'plastic' })
    m.lathe([[0.0192, 0.15], [0.0215, 0.153], [0.0215, 0.159], [0.0192, 0.162]], { color: 'steel', mat: 'metal' })
    m.ball(0.0275, { at: [0, 0.181, 0], color: '#5a5d64', mat: 'metal' })
    return Object.assign(this.thing(m, o), { grip: { kind: 'wrap', at: [0, 0.085, 0], along: 'y' } })
  }
  S_.umbrella = function (o = {}) {
    const m = new Model(), c = o.color ?? 'accent', n = 8, R = 0.5
    m.cyl(0.006, 1.04, { at: [0, 0.57, 0], color: 'steel', mat: 'metal' })
    m.tube([[0, 0.17, 0], [0, 0.06, 0], [0, 0.015, 0], [0.018, -0.012, 0], [0.042, -0.006, 0], [0.046, 0.014, 0]], 0.0125, { color: 'wood', mat: 'wood', n: 14, steps: 40 })
    const rings = []
    for (let k = 0; k <= 12; k++) {
      const f = k / 12, y = 1.1 - 0.2 * f ** 2.1
      rings.push(Array.from({ length: n * 6 }, (_, i) => { const a = (i / (n * 6)) * PI * 2, rib = abs(sin((a * n) / 2)); const q = max(0.004, R * sin(f * 1.45) / sin(1.45)) * (1 - 0.055 * rib * f); return [cos(a) * q, y + 0.018 * rib * f * f, -sin(a) * q] }))
    }
    const g = this.thing(m, o)
    g.add(new Model({ color: c, mat: 'fabric' }).loft([...rings].reverse(), { closeA: false, closeB: false }).mesh({ two: true }))
    const s = new Model({ color: 'steel', mat: 'metal' }).cyl(0.008, 0.05, { at: [0, 1.12, 0] })
    for (let k = 0; k < n; k++) { const a = (k / n) * PI * 2; s.tube([[0, 0.82, 0], [cos(a) * R * 0.5, 1.03, sin(a) * R * 0.5]], 0.0022, { n: 6 }) }
    g.add(s.mesh())
    // roof: how high the edge of the cloth is above the hand. carry() keeps it over the head.
    return Object.assign(g, { grip: { kind: 'wrap', at: [0, 0.11, 0], along: 'y', roof: 0.79 } })
  }
  S_.lampshade = function (o = {}) {
    const g = this.group(o)
    const kind = o.kind ?? 'table'
    const m = new Model({ color: o.stand ?? '#2a2c31', mat: 'metal' })
    let y = 0.36
    if (kind === 'table') m.cyl(0.075, 0.02, { at: [0, 0.01, 0] }).lathe([[0, 0.02], [0.045, 0.03], [0.06, 0.1], [0.03, 0.18], [0.012, 0.21], [0.01, 0.3], [0, 0.3]], { color: o.color ?? 'second', mat: 'ceramic' })
    if (kind === 'floor') (m.cyl(0.14, 0.025, { at: [0, 0.012, 0] }).cyl(0.012, 1.5, { at: [0, 0.75, 0] }), (y = 1.52))
    if (kind === 'pendant') (m.cyl(0.006, 3, { at: [0, 1.6, 0] }).cyl(0.03, 0.05, { at: [0, 0.12, 0] }), (y = 0))
    const R = kind === 'pendant' ? 0.24 : kind === 'floor' ? 0.2 : 0.13, h = R * 1.05
    g.add(m.mesh())
    const shade = new T.Mesh(new T.CylinderGeometry(kind === 'pendant' ? 0.05 : R * 0.72, R, h, 48, 1, true).translate(0, y, 0), kind === 'pendant' ? new Model({ color: o.shade ?? '#25272c', mat: 'metal' }).mesh({ two: true }).material : glowMat(o.light ?? '#ffc98c', 1, { two: true }))
    if (kind === 'pendant') {
      const p = new Model({ color: o.shade ?? '#25272c', mat: 'metal' }).lathe([[0.03, 0.12], [0.05, 0.11], [0.11, 0.07], [R, -0.06], [R - 0.004, -0.064], [0.1, 0.055], [0.03, 0.1]])
      g.add(p.mesh({ two: true }))
    } else g.add(shade)
    const bulb = shine(new T.SphereGeometry(kind === 'pendant' ? 0.05 : 0.03, 20, 14).translate(0, y - (kind === 'pendant' ? 0.03 : 0), 0), '#ffdfb0', 1)
    g.add(bulb)
    const l = this.lamp({ at: [0, y - 0.02, 0], color: o.light ?? '#ffb871', power: 0, reach: kind === 'table' ? 3.4 : 6, in: g })
    const cone = kind === 'pendant' ? this.lamp({ at: [0, y - 0.02, 0], to: [0, y - 2.2, 0], color: o.light ?? '#ffb871', angle: 52, power: 0, reach: 5, in: g, beam: o.beam ?? 0.055 }) : null
    g.power = o.power ?? 1
    this.tick(() => {
      if (kind !== 'pendant') shade.material.color.copy(shade.material.userData.base).multiplyScalar(0.08 + 1.9 * g.power)
      bulb.set(0.1 + 8 * g.power)
      l.power = (kind === 'pendant' ? 0.12 : 0.34) * g.power
      if (cone) cone.power = 1.1 * g.power
    })
    return g
  }
  /** Round clock. g.time is in minutes after midnight and can be moved with w.to(). */
  S_.clock = function (o = {}) {
    const g = this.group(o)
    const R = o.r ?? 0.16
    const m = new Model()
    m.lathe([[0, -0.02], [R, -0.02], [R * 1.06, -0.012], [R * 1.06, 0.022], [R * 1.0, 0.03], [R * 0.95, 0.022], [R * 0.94, 0.008], [0, 0.008]], { rot: [90, 0, 0], color: o.color ?? 'accent', mat: 'plastic' })
    m.cyl(R * 0.94, 0.004, { at: [0, 0, 0.009], rot: [90, 0, 0], color: 'paper', mat: 'paper', bevel: 0.0005, n: 56 })
    for (let k = 0; k < 12; k++) m.box(R * (k % 3 ? 0.022 : 0.045), R * (k % 3 ? 0.09 : 0.15), 0.002, { at: [sin((k / 6) * PI) * R * 0.78, cos((k / 6) * PI) * R * 0.78, 0.012], rot: [0, 0, -k * 30], color: '#23252b', r: 0 })
    if (o.bells) for (const s of [-1, 1]) m.ball(R * 0.36, { at: [s * R * 0.6, R * 1.08, 0], size: [1, 0.72, 1], rot: [0, 0, -s * 32], color: 'steel', mat: 'chrome' }).cyl(0.012, 0.06, { at: [s * R * 0.62, -R * 1.08, 0], rot: [0, 0, s * 22], color: 'steel', mat: 'metal' })
    g.add(m.mesh())
    const hand = (l, w, z, c) => {
      const h = new Model({ color: c, mat: 'plastic' }).box(w, l, 0.004, { at: [0, l * 0.42, 0], r: w * 0.3 }).mesh()
      h.position.z = z
      g.add(h)
      return h
    }
    const H1 = hand(R * 0.55, R * 0.075, 0.015, '#1d1f24'), M1 = hand(R * 0.8, R * 0.052, 0.02, '#1d1f24')
    g.time = o.time ?? 552
    this.tick(() => {
      M1.rotation.z = -((g.time % 60) / 60) * PI * 2
      H1.rotation.z = -((g.time % 720) / 720) * PI * 2
    })
    return g
  }

  // Signs and symbols with a body, for showing an idea.
  const SYMBOL = {
    heart: { pts: [[0, -0.46], [-0.3, -0.18], [-0.5, 0.1], [-0.46, 0.36], [-0.24, 0.47], [-0.06, 0.36], [0, 0.24], [0.06, 0.36], [0.24, 0.47], [0.46, 0.36], [0.5, 0.1], [0.3, -0.18]].reverse(), curve: true },
    star: { pts: Array.from({ length: 10 }, (_, k) => { const a = (k / 10) * PI * 2 + PI / 2, r = k % 2 ? 0.24 : 0.52; return [cos(a) * r, sin(a) * r] }), round: 0.06 },
    arrow: { pts: [[-0.5, -0.13], [0.05, -0.13], [0.05, -0.36], [0.52, 0], [0.05, 0.36], [0.05, 0.13], [-0.5, 0.13]], round: 0.05 },
    check: { pts: [[-0.5, -0.02], [-0.33, 0.14], [-0.12, -0.08], [0.34, 0.38], [0.5, 0.22], [-0.12, -0.4]].reverse(), round: 0.03 },
    cross: { pts: [[-0.12, 0], [-0.44, 0.32], [-0.32, 0.44], [0, 0.12], [0.32, 0.44], [0.44, 0.32], [0.12, 0], [0.44, -0.32], [0.32, -0.44], [0, -0.12], [-0.32, -0.44], [-0.44, -0.32]].reverse(), round: 0.04 },
    bolt: { pts: [[0.14, 0.52], [-0.34, -0.1], [-0.05, -0.1], [-0.16, -0.52], [0.34, 0.12], [0.05, 0.12]], bevel: 0.03 },
    bubble: { pts: [[-0.5, -0.2, 0.2], [-0.32, -0.27, 0.04], [-0.36, -0.5, 0.03], [-0.08, -0.3, 0.05], [0.5, -0.3, 0.2], [0.5, 0.36, 0.2], [-0.5, 0.36, 0.2]] },
    house: { pts: [[-0.4, -0.42], [0.4, -0.42], [0.4, 0.05], [0.54, 0.05], [0, 0.52], [-0.54, 0.05], [-0.4, 0.05]], round: 0.03, bevel: 0.035 },
    gear: { pts: Array.from({ length: 40 }, (_, k) => { const a = ((k + 0.5) / 40) * PI * 2, r = k % 5 < 2 || k % 5 > 3 ? 0.5 : 0.38; return [cos(a) * r, sin(a) * r] }), round: 0.02, hole: 0.17 },
  }
  /** heart, star, arrow, check, cross, bolt, bubble, house, gear, question, bulb, coin, key. One metre wide unless "size" says so. */
  S_.symbol = function (name, o = {}) {
    const c = o.color ?? 'accent', mat = o.mat ?? 'plastic'
    const m = new Model({ color: c, mat })
    const s = SYMBOL[name]
    if (s) {
      const hole = s.hole ? [Array.from({ length: 20 }, (_, k) => [cos((-k / 20) * PI * 2) * s.hole, sin((-k / 20) * PI * 2) * s.hole])] : []
      m.slab(s.pts, o.depth ?? 0.26, { round: s.round ?? 0, curve: s.curve, bevel: s.bevel ?? 0.075, holes: hole, soft: 62 })
    } else if (name === 'question') m.tube([[-0.22, 0.2, 0], [-0.17, 0.38, 0], [0.02, 0.46, 0], [0.21, 0.36, 0], [0.2, 0.15, 0], [0.04, 0.01, 0], [0, -0.18, 0]], 0.085, { n: 24, steps: 60 }).ball(0.105, { at: [0, -0.42, 0] })
    else if (name === 'coin') m.lathe([[0, -0.05], [0.4, -0.05], [0.42, -0.07], [0.48, -0.07], [0.5, -0.05], [0.5, 0.05], [0.48, 0.07], [0.42, 0.07], [0.4, 0.05], [0, 0.05]], { rot: [90, 0, 0], color: o.color ?? '#e3ae45', mat: 'metal', n: 64 }).slab(SYMBOL.star.pts.map(p => [p[0] * 0.5, p[1] * 0.5]), 0.14, { bevel: 0.03, round: 0.02, color: o.color ?? '#e3ae45', mat: 'metal' })
    else if (name === 'key') m.ring(0.17, 0.055, { at: [-0.3, 0, 0], mat: 'metal' }).cyl(0.045, 0.62, { at: [0.18, 0, 0], rot: [0, 0, 90], mat: 'metal' }).box(0.07, 0.17, 0.07, { at: [0.42, -0.1, 0], mat: 'metal', r: 0.02 }).box(0.07, 0.12, 0.07, { at: [0.28, -0.08, 0], mat: 'metal', r: 0.02 })
    const g = this.group(o)
    if (name === 'bulb') {
      const b = new Model({ color: 'steel', mat: 'metal' })
      for (let k = 0; k < 4; k++) b.ring(0.135 - k * 0.008, 0.025, { at: [0, -0.3 - k * 0.05, 0], rot: [90, 0, 0] })
      b.cyl(0.08, 0.06, { at: [0, -0.52, 0], color: '#22242a' }).cyl(0.13, 0.2, { at: [0, -0.38, 0] })
      g.add(b.mesh())
      const shell = shine(latheGeo([[0.13, -0.28], [0.15, -0.2], [0.25, -0.05], [0.32, 0.1], [0.33, 0.24], [0.27, 0.4], [0.15, 0.5], [0, 0.53]], 48), o.color ?? '#ffd08a', 1)
      g.add(shell)
      const l = this.lamp({ at: [0, 0.15, 0.1], color: o.color ?? '#ffc273', power: 0, reach: 6, in: g })
      g.power = o.power ?? 1
      this.tick(() => {
        shell.set(0.18 + 2.6 * g.power)
        l.power = 0.9 * g.power * g.scale.x
      })
    } else g.add(m.mesh())
    return g
  }
  S_.cloud = function (o = {}) {
    const r = Kit.random(o.seed ?? 5)
    const m = new Model({ color: o.color ?? '#cdd6e4', mat: 'matte' })
    for (const [x, y, z, R] of [[0, 0.1, 0, 0.42], [-0.42, 0, 0.05, 0.31], [0.44, 0.02, 0, 0.33], [-0.2, 0.25, -0.1, 0.33], [0.22, 0.28, 0.05, 0.3], [-0.74, -0.08, 0, 0.2], [0.76, -0.07, 0.03, 0.21], [0.1, -0.04, 0.25, 0.3]]) m.ball(R, { at: [x, y + r() * 0.04, z], size: [1.1, 0.88, 1] })
    return this.thing(m, o)
  }
  /** Soft hills or mountains around the horizon, a ring with a gap of "clear" metres. */
  // ================================================================ nature: land, water, plants
  // One land material works out rock, moss, sand and snow from where a point is. One plant material cuts needles and
  // leaves out of flat cards, bends them in the wind and lets the sun shine through. Everything is built once, when
  // the flight of the camera is known, so the fine detail sits exactly where it will be seen.

  /** Smooth numbers over a plane, always the same for the same seed. */
  const field = seed => {
    const r = Kit.random(seed), v = Float32Array.from({ length: 65536 }, () => r())
    const d = [0, 0, 0]
    /** Height 0 to 1, and how steeply it rises along x and z. */
    const rise = (x, z) => {
      const i = floor(x), j = floor(z), f = x - i, g = z - j
      const u = f * f * f * (f * (f * 6 - 15) + 10), w = g * g * g * (g * (g * 6 - 15) + 10)
      const du = 30 * f * f * (f * (f - 2) + 1), dw = 30 * g * g * (g * (g - 2) + 1)
      const A = (j & 255) << 8, B = ((j + 1) & 255) << 8, I = i & 255, K = (i + 1) & 255
      const a = v[A | I], b = v[A | K] - a, c = v[B | I] - a, e = v[B | K] - a - b - c
      d[0] = a + b * u + c * w + e * u * w
      d[1] = du * (b + e * w)
      d[2] = dw * (c + e * u)
      return d
    }
    const at = (x, z) => rise(x, z)[0]
    const sum = (x, z, n = 4) => {
      let s = 0, a = 0.5, k = 0
      for (let q = 0; q < n; q++) (s += a * at(x, z)), (k += a), ([x, z] = [x * 1.62 + z * 1.21 + 9.1, z * 1.62 - x * 1.21 + 3.7]), (a *= 0.5)
      return s / k
    }
    /** Broken rock: blocks with a tilt of their own and a crack around each. About -0.5 to 0.5. */
    const crag = (x, y) => {
      const i = floor(x), j = floor(y)
      let d1 = 9, d2 = 9, out = 0
      for (let b = j - 1; b <= j + 1; b++) for (let a = i - 1; a <= i + 1; a++) {
        const q = ((b & 255) << 8) | (a & 255), px = a + v[q] - x, py = b + v[q ^ 21845] - y, e = px * px + py * py
        if (e < d1) (d2 = d1), (d1 = e), (out = v[(q + 7919) & 65535] - 0.5 + px * (v[(q + 104) & 65535] - 0.5) * 0.9 + py * (v[(q + 5051) & 65535] - 0.5) * 0.9)
        else if (e < d2) d2 = e
      }
      return out - 0.35 * smooth(0.16, 0, sqrt(d2) - sqrt(d1))
    }
    return { rise, at, sum, crag }
  }

  /** Four chance numbers that belong to a spot, so two scenes in one place grow the same plants. */
  const spotLuck = (x, z, seed) => {
    let a = (Math.imul(x, 73856093) ^ Math.imul(z, 19349663) ^ Math.imul(seed + 1, 83492791)) | 0
    const next = () => ((a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d)), (a = Math.imul(a ^ (a >>> 12), 0x297a2d39)), (a ^= a >>> 15), (a = (a + 0x6d2b79f5) | 0), (a >>> 0) / 4294967296)
    return [next(), next(), next(), next()]
  }

  // ------------------------------------------------ the pictures leaves are cut from: red = shade, green = what is there, blue = how yellow
  let LEAVES = null
  function leafSheet() {
    if (LEAVES) return LEAVES
    const S = 1024, c = document.createElement('canvas'), r = Kit.random(77)
    c.width = c.height = S
    const g = c.getContext('2d')
    g.fillStyle = 'rgb(118,0,90)'
    g.fillRect(0, 0, S, S)
    g.lineCap = 'round'
    const ink = (shade, warm) => `rgb(${Math.round(shade * 255)},255,${Math.round(warm * 255)})`
    // A fir branch from left to right: side twigs, needles on both sides of each.
    for (let layer = 0; layer < 3; layer++) {
      const needles = new Path2D(), stems = new Path2D()
      const needle = (x, y, a, l) => {
        for (const s of [-1, 1]) {
          const b = a + s * (0.5 + r() * 0.35), q = l * (0.75 + r() * 0.5)
          needles.moveTo(x, y)
          needles.lineTo(x + cos(b) * q, y + sin(b) * q)
        }
      }
      stems.moveTo(0, 256)
      stems.lineTo(990, 256)
      for (let x = 20; x < 995; x += 9) needle(x, 256, 0, 34 - x * 0.012)
      for (let k = 0; k < 25; k++) {
        const x = 14 + k * 38 + r() * 12 + layer * 11, s = (k + (layer > 1 ? 1 : 0)) % 2 ? 1 : -1, f = x / S
        const len = (252 * (1 - f ** 2.1) * (0.8 + 0.2 * min(1, f * 5)) + 16) * (0.8 + r() * 0.32), a = s * (1.2 - 0.6 * min(1, f * 1.6) + r() * 0.16)
        let X = x, Y = 256, b = a
        stems.moveTo(X, Y)
        for (let q = 0; q < len; q += 8) {
          b = a * (1 - 0.3 * (q / len))
          X += cos(b) * 8
          Y += sin(b) * 8
          if (abs(Y - 256) > 238) break
          needle(X, Y, b, 22 - 9 * (q / len))
        }
        stems.lineTo(X, Y)
      }
      g.strokeStyle = ink(0.26, 0.55)
      g.lineWidth = 6
      if (layer < 2) g.stroke(stems)
      g.strokeStyle = ink([0.3, 0.44, 0.6][layer], [0.2, 0.35, 0.62][layer])
      g.lineWidth = 3.6
      g.stroke(needles)
    }
    // A bunch of round-tipped leaves.
    const leaf = (x, y, a, l, w, shade, warm) => {
      g.save()
      g.translate(x, y)
      g.rotate(a)
      g.fillStyle = ink(shade, warm)
      g.beginPath()
      g.moveTo(0, 0)
      g.bezierCurveTo(l * 0.25, -w, l * 0.75, -w * 0.85, l, 0)
      g.bezierCurveTo(l * 0.75, w * 0.85, l * 0.25, w, 0, 0)
      g.fill()
      g.fillStyle = ink(shade * 0.86, warm)
      g.beginPath()
      g.moveTo(0, 0)
      g.bezierCurveTo(l * 0.25, w, l * 0.75, w * 0.85, l, 0)
      g.fill()
      g.strokeStyle = ink(min(1, shade * 1.25), warm)
      g.lineWidth = 2.5
      g.beginPath()
      g.moveTo(0, 0)
      g.lineTo(l * 0.92, 0)
      g.stroke()
      g.restore()
    }
    g.save()
    g.beginPath()
    g.rect(2, 514, 508, 508)
    g.clip()
    for (let k = 0; k < 46; k++) {
      const a = k * 2.39996, d = 168 * sqrt((46 - k) / 46), q = 0.34 + 0.3 * (k / 46) + r() * 0.1
      leaf(256 + cos(a) * (d - 34), 768 + sin(a) * (d - 34), a + (r() - 0.5) * 1.5, 70 + r() * 26, 25 + r() * 7, q, 0.25 + r() * 0.5)
    }
    g.restore()
    // The hand-shaped leaf of a lupin, and a plain patch for stems and trunks.
    for (let k = 0; k < 9; k++) leaf(640, 640, (k / 9) * PI * 2 + 0.2, 116, 21, 0.42 + 0.05 * (k % 3), 0.35)
    // A whole fir seen from the side, for the ones far away.
    g.save()
    g.beginPath()
    g.rect(770, 514, 252, 276)
    g.clip()
    for (let k = 0; k < 21; k++) {
      const f = k / 21, y = 770 - 250 * f ** 0.88, len = 116 * (1 - f) ** 0.95 + 5
      for (let b = 0; b < 9; b++) {
        const a = ((b * 5) % 9) / 8, side = cos(a * PI), front = sin(a * PI), l = len * (0.62 + 0.42 * r()), x1 = 896 + side * l, drop = l * (0.42 - 0.35 * f) + front * 7 * (1 - f)
        const q = (0.13 + 0.26 * abs(side) + 0.2 * front * r()) * (0.75 + 0.4 * f)
        for (let u = 0; u < 1; u += 5 / max(6, abs(x1 - 896))) {
          const x = lerp(896, x1, u), Y = y + drop * u ** 1.3 - 5 * u * u
          g.strokeStyle = ink(q * (0.6 + 0.65 * u), 0.2 + 0.4 * u)
          g.lineWidth = 2.6
          g.beginPath()
          for (let j = 0; j < 3; j++) g.moveTo(x, Y), g.lineTo(x + Math.sign(side || 1) * (3 + 6 * r()), Y + (j - 0.9) * (3 + 4 * r()) * (1 - 0.5 * f))
          g.stroke()
        }
      }
    }
    g.strokeStyle = ink(0.4, 0.4)
    g.lineWidth = 3
    g.beginPath()
    g.moveTo(896, 540)
    g.lineTo(896, 520)
    g.stroke()
    g.restore()
    g.fillStyle = 'rgb(128,255,60)'
    g.fillRect(800, 806, 224, 218)
    const t = new T.CanvasTexture(c)
    t.flipY = false
    t.colorSpace = T.NoColorSpace
    t.anisotropy = 4
    t.generateMipmaps = true
    t.minFilter = T.LinearMipmapLinearFilter
    return (LEAVES = t)
  }
  const PLAIN = [0.9, 0.9]

  // ------------------------------------------------ the two materials
  const BLOW = { uBlow: { value: 1 } }
  // Own light rules: soft edges, and light that comes through from behind. Lamps far away cost nothing but time, so only the sun and the sky throw shadows here.
  const SOFTSUN = extra => T.ShaderChunk.lights_fragment_begin
    .replace(/getShadow\( spotShadowMap[^;]*;/, '1.0 : 1.0;')
    .replace('getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight ); ${extra}`)
  const THRU = /* glsl */ `
    varying vec3 vViewPosition;
    struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
    float gThru, gThin; vec3 gBack;
    void RE_Direct_Lambert( const in IncidentLight l, const in vec3 p, const in vec3 n, const in vec3 v, const in vec3 cn, const in LambertMaterial m, inout ReflectedLight o ) {
      float nl = dot(n, l.direction);
      float front = saturate(nl*.78+.22);
      float back = saturate(-nl*.6+.4), through = pow(saturate(dot(v, -l.direction)), 3.);
      o.directDiffuse += l.color*(front*BRDF_Lambert(m.diffuseColor) + gBack*gThin*gThru*(back*.16 + through*.55));
    }
    void RE_IndirectDiffuse_Lambert( const in vec3 i, const in vec3 p, const in vec3 n, const in vec3 v, const in vec3 cn, const in LambertMaterial m, inout ReflectedLight o ) { o.indirectDiffuse += i*BRDF_Lambert(m.diffuseColor); }
    #define RE_Direct RE_Direct_Lambert
    #define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert`
  /** For all that grows. cut: the shape comes out of the leaf sheet. sway = how much it moves, how thin it is, leaf or petal, how hidden. */
  function plantMat(cut) {
    const m = dress(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide, ...(cut ? { alphaMap: leafSheet(), alphaTest: 0.42 } : {}) }), {
      key: cut ? 'plantcut' : 'plant', surf: false, uniforms: BLOW, head: 'varying vec4 vSway;',
      patch(s) {
        s.vertexShader = s.vertexShader
          .replace('#include <common>', `#include <common>\n attribute vec4 sway; varying vec4 vSway; uniform float uTime, uBlow; ${NOISE}`)
          .replace('#include <begin_vertex>', `#include <begin_vertex>
            vSway = sway;
            #ifdef USE_INSTANCING
              mat4 wm = modelMatrix*instanceMatrix;
            #else
              mat4 wm = modelMatrix;
            #endif
            if (sway.x > .0001) {
              vec3 wp0 = (wm*vec4(transformed,1.)).xyz;
              float gust = vn(vec3(wp0.x*.22-uTime*.75, 3., wp0.z*.22-uTime*.22))*1.5-.28;
              float flut = sin(uTime*(2.6+fract(wp0.x*3.7)*1.3) + wp0.x*2.1+wp0.z*3.3 + wp0.y*1.3);
              vec3 push = vec3(gust+flut*.16, 0., gust*.3+flut*.12)*sway.x*uBlow;
              push.y = -length(push.xz)*.35;
              mat3 im3 = mat3(wm); transformed += (push*im3)/dot(im3[0],im3[0]);
            }`)
        s.fragmentShader = s.fragmentShader
          .replace('#include <lights_lambert_pars_fragment>', THRU)
          .replace('#include <alphamap_fragment>', `
            float yel = .35;
            #ifdef USE_ALPHAMAP
              vec4 lf = texture2D(alphaMap, vAlphaMapUv); vec2 tx = fwidth(vAlphaMapUv)*1024.;
              diffuseColor.a = lf.g*(1. + .13*clamp(log2(max(tx.x,tx.y)),0.,4.));
              diffuseColor.rgb *= .25 + lf.r*1.7; yel = lf.b;
            #endif
            float patchy = vn(vWp*.7)*.6 + vn(vWp*.13+5.)*.4;
            diffuseColor.rgb *= mix(vec3(1.), mix(vec3(.84,.92,1.0), vec3(1.18,1.04,.70), clamp(yel*.7+patchy*.7-.2,0.,1.)), vSway.z);`)
          .replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;')
          .replace('#include <lights_fragment_begin>', `gThin = vSway.y; gThru = .35; gBack = diffuseColor.rgb*mix(vec3(1.25), vec3(1.55,1.35,.6), vSway.z);\n` + SOFTSUN(`
            #if UNROLLED_LOOP_INDEX == 0
              directLight.color *= vSway.w; gThru = 1.;
            #elif UNROLLED_LOOP_INDEX == 1
              directLight.color *= vSway.w*vSway.w; gThru = 0.;
            #else
              directLight.color *= .45*vSway.w;
            #endif`))
          .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n reflectedLight.indirectDiffuse *= vSway.w*vSway.w;')
      },
    })
    return m
  }
  const plants = cut => (MATS[cut ? 'leafy' : 'stalky'] ??= plantMat(cut))

  /** Rock, moss, soil, sand and snow for everything from a stone to a mountain. */
  function landMat(o = {}) {
    const own = {
      uRock: { value: col(o.rock ?? '#787674') }, uRock2: { value: col(o.rock2 ?? '#48464b') }, uMoss: { value: col(o.moss ?? '#4d6130') }, uSoil: { value: col(o.soil ?? '#4c3d2c') },
      uSnow: { value: new T.Vector4(o.snowLine ?? 1e4, o.snowBand ?? 8, 0, 0) }, uLv: { value: o.level ?? -99 },
    }
    const m = dress(new T.MeshLambertMaterial({ color: 0xffffff }), {
      key: 'land', surf: false, uniforms: own,
      head: `varying vec4 vHa, vHb; varying float vKind; varying vec3 vNw; uniform vec3 uRock, uRock2, uMoss, uSoil; uniform vec4 uSnow; uniform float uLv; float gOpen;
        // The same soft noise as vn, together with the way it rises, so bumps are exact at any distance.
        vec4 vnd(vec3 p){ vec3 i=floor(p), f=fract(p), u=f*f*(3.-2.*f), d=6.*f*(1.-f);
          float a=h31(i), b=h31(i+vec3(1,0,0)), c=h31(i+vec3(0,1,0)), e=h31(i+vec3(1,1,0)), g=h31(i+vec3(0,0,1)), h=h31(i+vec3(1,0,1)), k=h31(i+vec3(0,1,1)), l=h31(i+vec3(1,1,1));
          float x0=mix(a,b,u.x), x1=mix(c,e,u.x), x2=mix(g,h,u.x), x3=mix(k,l,u.x), y0=mix(x0,x1,u.y), y1=mix(x2,x3,u.y);
          return vec4(mix(y0,y1,u.z), d.x*mix(mix(b-a,e-c,u.y),mix(h-g,l-k,u.y),u.z), d.y*mix(x1-x0,x3-x2,u.z), d.z*(y1-y0)); }
        float edgeOf(int k){ k = k&7; return k<4 ? vHa[k] : vHb[k-4]; }
        // How much of a light far away gets past the mountains around this point.
        float past(vec3 dv){ vec3 d = inverseTransformDirection(dv, viewMatrix); float a = atan(d.x,d.z)*1.2732395+8.; int k = int(floor(a)); return smoothstep(-.035,.05, d.y - mix(edgeOf(k), edgeOf(k+1), fract(a))); }`,
      patch(s) {
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\n attribute vec4 ha, hb; attribute float kind; varying vec4 vHa, vHb; varying float vKind; varying vec3 vNw;')
          .replace('#include <begin_vertex>', '#include <begin_vertex>\n vHa = ha; vHb = hb; vKind = kind; vNw = mat3(modelMatrix)*normal;')
        s.fragmentShader = s.fragmentShader
          .replace('#include <color_fragment>', `
            vec3 nw = normalize(vNw); float far_ = length(vViewPosition); float fp = far_*.0009;
            // Bumps on bumps, from boulders down to grains, as far as the eye can tell them apart.
            float fr = .085, lo = 0., mid = 0., sum = .001, amp = 1.; vec3 up = vec3(0.);
            for (int i=0;i<10;i++) { float w = 1.-smoothstep(.22,.6,fr*fp); if (w<=0.) break;
              vec3 st = vec3(1.,.6,1.); vec4 v = vnd(vWp*fr*st+float(i)*7.31); float rg = 1.-abs(v.x*2.-1.);
              up += v.yzw*st*((v.x<.5?3.:-3.)*rg+.3)*w*amp; if (i<3) lo += v.x*.333; if (i>0&&i<7) { mid += rg*w; sum += w; } fr *= 2.07; amp *= .92; }
            mid = clamp((mid/sum-.47)*1.45+.42, 0., 1.);
            float grit = vn(vWp*9.)*(1.-smoothstep(.02,.06,fp)) ;
            float flat_ = nw.y + (lo-.5)*.42 + (mid-.4)*.22;
            // rock: two tones in layers, darker in the cracks
            float band = vn(vec3(vWp.x*.07, vWp.y*.55+lo*2.2, vWp.z*.07));
            vec3 rock = mix(uRock2, uRock, smoothstep(.05,.62, band*.5+lo*.5))*(.42+1.25*mid)*(.86+.28*grit);
            rock *= mix(vec3(1.), vec3(1.12,.98,.84), smoothstep(.4,.8,vn(vWp*.16+3.))*.5);
            // the real rock on top: one size for what is near, a bigger one for a whole cliff
            vec4 near_ = vec4(0.), wide_ = vec4(0.);
            if (uTexOn > .5) { float rocky = 1.-smoothstep(.55,.85,flat_)*.75;
              if (far_ < 90.) near_ = laid(vWp, nw, 7, 1., .42)*(1.-smoothstep(35.,90.,far_))*rocky;
              wide_ = laid(vWp+3.7, nw, 7, 1., .085)*smoothstep(4.,16.,far_)*(1.-smoothstep(150.,420.,far_)*.7)*rocky;
              rock *= clamp(1. + near_.w*1.1 + wide_.w*1.3, .3, 1.9); }
            // moss and grass on what lies flat, bare soil between
            float green = smoothstep(.60,.80, flat_ - vKind*.16)*(1.-smoothstep(-2.6,-1.2,(vWp.y-uSnow.x)/uSnow.y+lo));
            vec3 moss = uMoss*(.45+.75*vn(vWp*1.7)+.35*grit)*mix(vec3(1.),vec3(1.25,1.05,.6),vn(vWp*.23+9.));
            moss = mix(moss, uSoil*(.55+.6*mid), smoothstep(.55,.95, vn(vWp*.55+2.)*.6+mid*.7)*.7);
            moss *= mix(1., .42, smoothstep(.8,5.,vWp.y)); vec3 c = mix(rock, moss, green);
            // wet stones and sand next to the water
            float over = vWp.y-uLv, sand = (1.-smoothstep(.10,.34, over+(lo-.5)*.3))*step(-90.,uLv)*(1.-vKind);
            float peb = smoothstep(.25,.7,vn(vWp*vec3(8.,3.,8.)));
            c = mix(c, mix(uSoil, uRock, .35+.4*peb)*(.45+.5*peb), sand);
            c *= mix(1., .42, (1.-smoothstep(.0,.16,over+(lo-.5)*.12))*step(-90.,uLv));
            // snow stays where it is high and not too steep
            float line = uSnow.x + (lo-.5)*uSnow.y*2.4;
            float white = smoothstep(-.10,.10,(vWp.y-line)/uSnow.y+(mid-.42)*1.3)*smoothstep(.52,.62, nw.y+(lo-.5)*.55-(mid-.42)*.34+clamp((vWp.y-line)/uSnow.y,0.,2.)*.05);
            c = mix(c, vec3(.80,.85,.93)*(.93+.1*lo), white);
            green *= 1.-white;
            diffuseColor.rgb = c;
            float cave = mix(.35+1.15*mid, 1., max(white*.75, green*.8));`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
            up += (near_.xyz*2.6 + wide_.xyz*3.2)*(1.-max(white*.85, max(green*.8, sand*.7)));
            up *= mix(.25, .07, max(white*.9, max(green*.8, sand*.6))); normal = normalize(normal - mat3(viewMatrix)*(up - nw*dot(up,nw)));
            gOpen = clamp(1.-dot(vHa+vHb,vec4(.125))*1.15,0.,1.)*min(cave,1.1);`)
          .replace('#include <lights_fragment_begin>', SOFTSUN(`
            #if UNROLLED_LOOP_INDEX < 2
              directLight.color *= past(directLight.direction)*min(cave+.25,1.05);
            #else
              directLight.color *= .4*gOpen;
            #endif`))
          .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n reflectedLight.indirectDiffuse *= gOpen*.75;')
          .replace('#include <opaque_fragment>', 'outgoingLight = cap(outgoingLight, 1.9);\n#include <opaque_fragment>')
      },
    })
    m.userData.own = own
    return m
  }
  /** Gives any shape the few extra numbers the land material wants. kind 1 = bare rock, 0 = ground. */
  const asLand = (geo, kind = 1) => {
    const n = geo.attributes.position.count
    if (!geo.attributes.ha) {
      geo.setAttribute('ha', new T.BufferAttribute(new Float32Array(n * 4), 4))
      geo.setAttribute('hb', new T.BufferAttribute(new Float32Array(n * 4), 4))
    }
    geo.setAttribute('kind', new T.BufferAttribute(new Float32Array(n).fill(kind), 1))
    return geo
  }

  // ------------------------------------------------ growing things out of cards, stalks and petals
  class Sprout {
    constructor() { this.p = []; this.n = []; this.c = []; this.u = []; this.s = []; this.i = [] }
    v(p, n, c, u = PLAIN, s = [0, 0, 0, 1]) {
      const l = hypot(...n) || 1
      this.p.push(p[0], p[1], p[2])
      this.n.push(n[0] / l, n[1] / l, n[2] / l)
      this.c.push(c.r, c.g, c.b)
      this.u.push(u[0], u[1])
      this.s.push(s[0], s[1], s[2], s[3])
      return this.p.length / 3 - 1
    }
    tri(a, b, c) { this.i.push(a, b, c) }
    quad(a, b, c, d) { this.i.push(a, b, c, a, c, d) }
    /** A round stalk through points. */
    stalk(pts, r, c, { n = 6, sway = () => 0, dark = () => 1 } = {}) {
      let last = null
      pts.forEach((p, k) => {
        const q = pts[min(k + 1, pts.length - 1)], o = pts[max(k - 1, 0)]
        const d = new T.Vector3(q[0] - o[0], q[1] - o[1], q[2] - o[2]).normalize()
        const a = new T.Vector3(0, 0, 1).cross(d)
        if (a.lengthSq() < 0.02) a.set(1, 0, 0).cross(d)
        a.normalize()
        const b = d.clone().cross(a), R = r(k / (pts.length - 1)), ring = []
        for (let j = 0; j < n; j++) {
          const x = cos((j / n) * PI * 2), y = sin((j / n) * PI * 2), m = [a.x * x + b.x * y, a.y * x + b.y * y, a.z * x + b.z * y]
          ring.push(this.v([p[0] + m[0] * R, p[1] + m[1] * R, p[2] + m[2] * R], m, c, PLAIN, [sway(k / (pts.length - 1)), 0, 0, dark(k / (pts.length - 1))]))
        }
        if (last) for (let j = 0; j < n; j++) this.quad(last[j], last[(j + 1) % n], ring[(j + 1) % n], ring[j])
        last = ring
      })
      return this
    }
    geo() {
      const g = new T.BufferGeometry()
      for (const [k, a, n] of [['position', this.p, 3], ['normal', this.n, 3], ['color', this.c, 3], ['uv', this.u, 2], ['sway', this.s, 4]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(a), n))
      g.setIndex(this.i)
      return g
    }
  }
  /** Many copies of one plant. list: [x, y, z, turn, size, colour] */
  const crowd = (geo, list, cut, { cast = true, lean = 0 } = {}) => {
    const m = new T.InstancedMesh(geo, plants(cut), max(1, list.length))
    const M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), P = new T.Vector3(), K = new T.Vector3(), white = new T.Color(1, 1, 1)
    list.forEach((q, k) => {
      E.set(lean * sin(q[0] * 91.7 + q[2] * 13), q[3], lean * sin(q[2] * 71.3 + q[0] * 5), 'YXZ')
      m.setMatrixAt(k, M.compose(P.set(q[0], q[1], q[2]), Q.setFromEuler(E), K.setScalar(q[4])))
      m.setColorAt(k, q[5] ?? white)
    })
    m.count = list.length
    m.castShadow = cast
    m.receiveShadow = true
    return m
  }

  /** A fir of height 1. fine: 0 seen from far away, 1 across a field, 2 next to you. */
  function firGeo(seed, fine, color) {
    const r = Kit.random(seed * 31 + 5), S = new Sprout(), c0 = col(color)
    if (!fine) {
      for (let k = 0; k < 3; k++) {
        const a = (k / 3) * PI + r() * 0.3, ca = cos(a), sa = sin(a)
        S.quad(...[[-1, 0], [1, 0], [1, 1], [-1, 1]].map(([i, j]) => S.v([ca * i * 0.232, -0.01 + j * 1.02, sa * i * 0.232], [ca * i * 0.75, 0.55, sa * i * 0.75], c0.clone().multiplyScalar(j ? 1.0 : 0.62), [(896 + i * 124) / 1024, (j ? 516 : 788) / 1024], [0.03 * j, 0.3, 1, lerp(0.5, 0.86, j)])))
      }
      return S.geo()
    }
    const levels = [9, 19, 30][fine], bark = col('#3d3128')
    if (fine) S.stalk([[0, -0.03, 0], [0.004, 0.3, 0.003], [0, 0.65, 0], [0, 0.97, 0]], u => 0.017 * (1 - 0.88 * u), bark, { n: fine > 1 ? 9 : 5, sway: u => 0.03 * u * u, dark: u => 0.5 - 0.2 * u })
    for (let k = 0; k < levels; k++) {
      const f = (k + (fine ? r() * 0.4 : 0)) / levels, y0 = 0.075 + 0.9 * f ** 0.86
      const len0 = 0.2 * (1 - f) ** 0.92 + 0.017, n = Math.round(lerp([5, 7, 9][fine], [4, 5, 6][fine], f)), turn = r() * 6
      for (let b = 0; b < n; b++) {
        const a = turn + ((b + (r() - 0.5) * 0.5) / n) * PI * 2, len = len0 * (0.72 + 0.46 * r()), w = len * [1.3, 0.95, 0.66][fine] + 0.016, y = y0 + (r() - 0.5) * 0.02
        const up = [lerp(-1.0, -0.8, f), lerp(-0.62, 0, f ** 1.2), lerp(-0.55, 0.42, f ** 1.2)][fine] + (r() - 0.5) * 0.26, ca = cos(a), sa = sin(a), steps = [1, 2, 3][fine]
        const tone = c0.clone().multiplyScalar(0.78 + r() * 0.44)
        const rows = []
        for (let q = 0; q <= steps; q++) {
          const u = q / steps, d = len * u, h = y + d * up - len * 0.24 * u * (1 - u) * 1.6 + len * 0.16 * u * u
          const shade = lerp(0.34, 1, u ** 0.7), hid = lerp(0.3, 1, u) * lerp(0.74, 1, f), t = tone.clone().multiplyScalar(shade)
          const out = [ca * (0.55 + 0.4 * u), 0.72 + 0.2 * u, sa * (0.55 + 0.4 * u)], row = []
          for (const s of fine ? [-1, 0, 1] : [-1, 1]) {
            const e = s * w * 0.5
            row.push(S.v([ca * d - sa * e, h - abs(s) * w * (fine ? 0.27 : 0), sa * d + ca * e], [out[0] - sa * s * 0.45, out[1], out[2] + ca * s * 0.45], t, [lerp(0.004, 0.985, u), 0.25 + s * 0.243], [0.05 * u * (0.4 + f) + 0.03 * f, 0.55, 1, hid]))
          }
          rows.push(row)
        }
        for (let q = 0; q < steps; q++) for (let s = 0; s < rows[0].length - 1; s++) S.quad(rows[q][s], rows[q][s + 1], rows[q + 1][s + 1], rows[q + 1][s])
      }
    }
    // The leader on top.
    for (const a of [0, PI / 2]) {
      const t = c0.clone().multiplyScalar(0.8), w = [0.02, 0.013, 0.008][fine], q = [[-w, 0.95], [w, 0.95], [w * 0.4, 1.02], [-w * 0.4, 1.02]].map(([x, y], k) => S.v([cos(a) * x, y, sin(a) * x], [0, 0.6, 0.6], t, [k > 1 ? 0.98 : 0.7, 0.25 + (x > 0 ? 0.08 : -0.08)], [0.05, 0.3, 1, 0.8]))
      S.quad(...q)
    }
    return S.geo()
  }
  /** A round leafy tree of height 1: trunk, boughs, and a crown of leaf bunches. */
  function leafyGeo(seed, fine, color) {
    const r = Kit.random(seed * 17 + 3), S = new Sprout(), c0 = col(color), bark = col('#54402f')
    const wood = (pts, a, b, n) => {
      const c = new T.CatmullRomCurve3(pts.map(vec))
      S.stalk(c.getPoints(fine > 1 ? 9 : 4).map(p => [p.x, p.y, p.z]), u => lerp(a, b, u) * (1 + 0.35 * max(0, 1 - u * 7) * (a > 0.025 ? 1 : 0)), bark, { n: fine > 1 ? n : 5, sway: u => 0.01 * u, dark: () => 0.72 })
    }
    if (fine) wood([[0, -0.02, 0], [0.01, 0.2, 0.006], [-0.006, 0.42, 0], [0.012, 0.66, 0.004]], 0.036, 0.014, 11)
    // The crown is a heap of rounded clumps.
    const clumps = [[0.03, 0.82, 0.02, 0.15], [0, 0.63, 0, 0.17]]
    const N = [5, 7, 9][fine]
    for (let k = 0; k < N; k++) {
      const a = k * 2.39996 + r() * 0.5, d = 0.17 + r() * 0.1, y = 0.5 + 0.3 * r()
      clumps.push([cos(a) * d, y, sin(a) * d, 0.09 + r() * 0.06])
      if (fine) wood([[0, 0.3 + 0.16 * r(), 0], [cos(a) * d * 0.45, y - 0.13, sin(a) * d * 0.45], [cos(a) * d, y, sin(a) * d]], 0.014, 0.005, 6)
    }
    const per = [10, 22, 44][fine], size = [0.17, 0.115, 0.088][fine], C = new T.Vector3(0, 0.63, 0), v = new T.Vector3()
    for (const [x, y, z, R] of clumps)
      for (let k = 0; k < per; k++) {
        const yy = 1 - (2 * (k + 0.5)) / per, q = sqrt(1 - yy * yy), a = k * 2.39996 + x * 40
        const n = [cos(a) * q, yy, sin(a) * q], d = R * (0.8 + r() * 0.32), p = [x + n[0] * d, y + n[1] * d * 0.86, z + n[2] * d]
        // Nothing grows deep inside, where another clump covers it.
        if (clumps.some(o => hypot(o[0] - p[0], (o[1] - p[1]) / 0.86, o[2] - p[2]) < o[3] * 0.72)) continue
        v.set(p[0] - C.x, (p[1] - C.y) * 1.1, p[2] - C.z)
        const depth = clamp((v.length() - 0.1) / 0.26), low = clamp((p[1] - 0.4) / 0.42)
        const hid = lerp(0.36, 1, depth * 0.55 + low * 0.45), tone = c0.clone().multiplyScalar((0.72 + r() * 0.5) * lerp(0.62, 1.06, low))
        // A card roughly facing out, turned at random, its light taken from the clump and the whole crown.
        const N3 = new T.Vector3(...n).multiplyScalar(0.8).add(v.normalize()).add(new T.Vector3(0, 0.25, 0)).normalize()
        const face = new T.Vector3(n[0] + (r() - 0.5) * 1.5, n[1] + (r() - 0.5) * 1.3, n[2] + (r() - 0.5) * 1.5).normalize()
        const A = new T.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).cross(face).normalize(), B = face.clone().cross(A), s = size * (0.8 + r() * 0.45)
        const ids = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => S.v([p[0] + (A.x * i + B.x * j) * s, p[1] + (A.y * i + B.y * j) * s, p[2] + (A.z * i + B.z * j) * s], [N3.x + (A.x * i + B.x * j) * 0.25, N3.y + (A.y * i + B.y * j) * 0.25, N3.z + (A.z * i + B.z * j) * 0.25], tone, [0.25 + i * 0.247, 0.75 + j * 0.247], [0.035 + 0.02 * r(), 0.6, 1, hid]))
        S.quad(...ids)
      }
    return S.geo()
  }
  const TREES = new Map()
  const treeGeo = (kind, seed, fine, color) => {
    const key = [kind, seed, fine, col(color).getHexString()].join()
    if (!TREES.has(key)) TREES.set(key, (kind === 'pine' ? firGeo : leafyGeo)(seed, fine, color))
    return TREES.get(key)
  }
  const GREEN = { pine: '#4f7548', round: '#668550' }

  /** The wind blows in the whole scene: w.to(w, { wind: 2.5 }, at) for a gust, 0 for none. */
  S_.wind = 1
  S_.breeze = function () {
    if (this.windy) return
    this.windy = true
    this.tick(() => (BLOW.uBlow.value = this.wind))
  }
  const bareTree = S_.tree
  S_.tree = function (o = {}) {
    const kind = o.kind ?? 'round'
    if (kind === 'bare') return bareTree.call(this, o)
    this.breeze()
    const g = this.group(o)
    g.add(crowd(treeGeo(kind, (o.seed ?? 7) % 97, 2, o.color && o.color !== 'leaf' ? o.color : GREEN[kind] ?? GREEN.round), [[0, 0, 0, (o.seed ?? 7) * 1.7, o.h ?? 3.4]], true))
    return this.wall(g, true)
  }

  // ------------------------------------------------ the lie of the land
  /** Where the camera will be and what it sees, at 24 moments of the scene. */
  S_.flight = function () {
    if (this.flown) return this.flown
    const out = [], L = this.length
    const a = 0, b = L
    for (let k = 0; k < 24; k++) {
      const t = lerp(a, max(a, b), k / 23)
      this.seek(t)
      const v = this.view(t), eye = this.eye(v), dx = v.look.x - eye.x, dz = v.look.z - eye.z, l = hypot(dx, dz) || 1
      out.push({ eye, look: v.look, dx: dx / l, dz: dz / l, l, half: Math.atan(Math.tan((v.lens / 2) * DEG) * (W / H)) + 0.06, wide: v.wide })
    }
    this.seek(0)
    return (this.flown = out)
  }
  /** How near the camera ever gets to a spot it can see, or Infinity. */
  const seenFrom = (fly, x, z, room = 1, low = false) => {
    let best = Infinity
    for (const f of fly) {
      const X = x - f.eye.x, Z = z - f.eye.z, d = hypot(X, Z)
      // What is low and right under the lens is out of the picture.
      if (d >= best || (low && d < f.eye.y)) continue
      const ahead = X * f.dx + Z * f.dz, side = abs(X * f.dz - Z * f.dx)
      if (ahead > -room && side < ahead * Math.tan(f.half) + room) best = d
    }
    return best
  }
  /** Things that stand on the ground, as [x, z, half width, half depth], so nothing grows through them. */
  S_.standing = function () {
    if (this.stood) return this.stood
    const out = [], box = new T.Box3(), all = []
    const skip = new Set([this.ground, this.scene.children[0]])
    for (const c of this.scene.children) if (!skip.has(c) && !c.userData.soft && !c.isLight && !(c instanceof Person)) all.push(c)
    for (const c of all) {
      const b = boxOf(c)
      if (b.isEmpty()) continue
      box.copy(b).applyMatrix4(c.matrixWorld)
      if (box.min.y > 0.6 || box.max.x - box.min.x > 60) continue
      out.push([(box.min.x + box.max.x) / 2, (box.min.z + box.max.z) / 2, (box.max.x - box.min.x) / 2, (box.max.z - box.min.z) / 2, c.userData.wet])
    }
    return (this.stood = out)
  }
  /** Where people are during the scene. */
  S_.feet = function () {
    if (this.trod) return this.trod
    const out = [], p = new T.Vector3()
    for (let k = 0; k < 12 && this.people.length; k++) {
      this.seek((k / 11) * this.length)
      for (const q of this.people) if (out.length < 400) if (q.getWorldPosition(p).y < 0.06) out.some(o => hypot(o[0] - p.x, o[1] - p.z) < 0.15) || out.push([p.x, p.z])
    }
    if (this.people.length) this.seek(0)
    return (this.trod = out)
  }

  /** The ground of a landscape. It stays level around people and things, sinks into lakes and climbs to the mountains. */
  S_.land = function () {
    if (this.land_) return this.land_
    const F = field(5), L = (this.land_ = { lakes: [], cliffs: [], peaks: null, F })
    this.breeze()
    this.haze = 0.55
    let flat = null
    L.y = (x, z) => {
      flat ??= [...this.standing().map(b => [b[0], b[1], hypot(b[2], b[3])]), ...this.feet().map(p => [p[0], p[1], 1])]
      let near = Infinity
      for (const p of flat) near = min(near, hypot(x - p[0], z - p[1]) - p[2])
      // Along a road the land is level.
      for (const r of this.roads ?? []) for (let k = 0; k < r.path.length; k += 3) near = min(near, hypot(x - r.path[k][0], z - r.path[k][1]) - r.width / 2 - 1)
      let y = smooth(2, 26, near) * (F.sum(x * 0.05 + 3, z * 0.05, 3) - 0.45) * 1.5
      if (L.peaks) y += L.peaks(x, z)
      for (const l of L.lakes) y = l.bank(x, z, y)
      for (const c of L.cliffs) y = c.top(x, z, y)
      return y
    }
    this.later.push(() => this.layLand(L))
    return L
  }
  S_.layLand = function (L) {
    // Falling water needs something to fall into.
    if (L.cliffs.length && !L.lakes.length) this.lake({ at: L.cliffs[0].pool.slice(0, 2), w: 13, d: 9 })
    const fly = this.flight(), plain = [undefined, null, false, 'grass'].includes(this.o.floor) || L.lakes.length
    const level = L.lakes.length ? L.lakes[0].level : -99
    const mat = (L.mat ??= landMat({}))
    const own = mat.userData.own
    own.uLv.value = level
    if (L.look) for (const [k, v] of Object.entries(L.look)) own[k].value.copy?.(v)
    // Rows and columns of points spread out from where the camera is, close together where it looks.
    const cx = fly.reduce((s, f) => s + f.eye.x, 0) / fly.length, cz = fly.reduce((s, f) => s + f.eye.z, 0) / fly.length
    const a0 = atan2(fly[0].dx, fly[0].dz)
    let lo = 0, hi = 0
    for (const f of fly) {
      let d = atan2(f.dx, f.dz) - a0
      d -= Math.round(d / (PI * 2)) * PI * 2
      lo = min(lo, d - f.half - 0.1)
      hi = max(hi, d + f.half + 0.1)
    }
    const span = min(hi - lo, PI * 1.9), inN = Math.round(clamp(span * 420, 330, 620)), outN = 70
    const ang = []
    for (let k = 0; k < inN; k++) ang.push(a0 + lo + (span * k) / inN)
    for (let k = 0; k <= outN; k++) ang.push(a0 + lo + span + ((PI * 2 - span) * k) / outN)
    const p = L.peaks, off = p ? hypot(cx - p.x, cz - p.z) : 0
    const r1 = p ? max(20, p.clear * 0.75 - off) : 380, r2 = p ? p.clear * 1.95 + off : 400
    const rad = [0.05]
    for (let r = 0.5; r < r1; r *= 1.036) rad.push(r)
    if (p) for (let k = 0; k <= 150; k++) rad.push(lerp(r1, r2, (k / 150) ** 1.15))
    const nu = ang.length, nv = rad.length, pos = new Float32Array(nu * nv * 3), idx = new Uint32Array((nu - 1) * (nv - 1) * 6)
    let q = 0
    for (const r of rad) for (const a of ang) {
      const x = cx + sin(a) * r, z = cz + cos(a) * r
      pos[q++] = x
      pos[q++] = plain || r > r1 ? L.y(x, z) : -0.5
      pos[q++] = z
    }
    q = 0
    for (let j = 0; j < nv - 1; j++) for (let i = 0; i < nu - 1; i++) {
      const a = j * nu + i
      idx[q++] = a; idx[q++] = a + nu; idx[q++] = a + nu + 1; idx[q++] = a; idx[q++] = a + nu + 1; idx[q++] = a + 1
    }
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.BufferAttribute(pos, 3))
    g.setIndex(new T.BufferAttribute(idx, 1))
    g.computeVertexNormals()
    if (p) this.horizons(g, L, rad, nu, p)
    const m = new T.Mesh(asLand(g, 0), mat)
    m.receiveShadow = true
    m.frustumCulled = false
    m.renderOrder = 1
    m.userData.soft = true
    this.scene.add(m)
    if (plain && this.ground) {
      this.scene.remove(this.ground)
      this.mirrors = []
      this.mirror = false
    }
    for (const l of L.lakes) l.fill(pos, idx, L)
  }
  /** For every far point: how high the land stands around it, in eight directions. With it any sun throws the right shadows. */
  S_.horizons = function (g, L, rad, nu, p) {
    const N = 230, R = p.clear * 1.95, step = (R * 2) / N, H_ = new Float32Array(N * N)
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) H_[j * N + i] = p(p.x - R + (i + 0.5) * step, p.z - R + (j + 0.5) * step)
    const P = g.attributes.position.array, n = P.length / 3, A = new Float32Array(n * 4), B = new Float32Array(n * 4)
    const from = rad.findIndex(r => r > 24) * nu
    const dirs = Array.from({ length: 8 }, (_, k) => [sin((k * PI) / 4), cos((k * PI) / 4)]), far = [1.2, 2.1, 3.2, 4.6, 6.5, 9, 13, 18, 25]
    for (let v = max(0, from); v < n; v++) {
      const x = (P[v * 3] - p.x + R) / step - 0.5, z = (P[v * 3 + 2] - p.z + R) / step - 0.5, y = P[v * 3 + 1]
      for (let k = 0; k < 8; k++) {
        let best = 0
        for (const d of far) {
          const i = Math.round(x + dirs[k][0] * d), j = Math.round(z + dirs[k][1] * d)
          if (i < 0 || j < 0 || i >= N || j >= N) break
          const up = (H_[j * N + i] - y) / (d * step)
          if (up > best) best = up
        }
        ;(k < 4 ? A : B)[v * 4 + (k & 3)] = best / sqrt(1 + best * best)
      }
    }
    g.setAttribute('ha', new T.BufferAttribute(A, 4))
    g.setAttribute('hb', new T.BufferAttribute(B, 4))
  }

  /** Rocky mountains all around, "clear" metres away and h high, with snow above the snow line (snow 0 to 1). */
  S_.mountains = function (o = {}) {
    const L = this.land(), F = field(o.seed ?? 9), [cx, , cz] = vec(o.at ?? [0, 0]).toArray(), clear = o.clear ?? 80, h = o.h ?? 44
    const s = 1.55 / clear, snow = o.snow ?? 0.6
    // Whichever way the camera looks, the highest top there is about h: worked out once for 24 directions.
    let tall = null
    const scale = (x, z) => {
      if (tall === 0) return 1
      if (!tall) {
        tall = 0
        const top = Array.from({ length: 96 }, (_, i) => { let m = 0; for (let k = 0; k < 22; k++) { const d = clear * (0.9 + k * 0.045), a = (i / 96) * PI * 2; m = max(m, peaks(cx + sin(a) * d, cz + cos(a) * d)) } return m })
        tall = Array.from({ length: 24 }, (_, i) => { let m = 1; for (let k = -4; k <= 4; k++) m = max(m, top[(i * 4 + k + 96) % 96]); return clamp((h * 0.86) / max(1, m - 0.14 * h), 0.7, 2.4) })
      }
      const a = (atan2(x - cx, z - cz) / (PI * 2)) * 24 + 48, i = floor(a), f = smooth(0, 1, a - i)
      return lerp(tall[i % 24], tall[(i + 1) % 24], f)
    }
    const peaks = (x, z) => {
      const r = hypot(x - cx, z - cz)
      if (r < clear * 0.4) return 0
      // First a long slope for the forest, then the wall.
      const foot = smooth(clear * 0.4, clear * 1.25, r), e = smooth(clear * 0.82, clear * 1.5, r)
      let X = x * s + 11.3, Z = z * s + 4.1
      let y = h * 0.24 * foot * foot * (0.55 + 0.9 * F.at(X * 0.9, Z * 0.9))
      if (e <= 0) return y
      // Rain has cut into these: where a layer is already steep, the finer layers count for less.
      let a = 0.5, dx = 0, dz = 0, sum = 0
      const wx = F.at(X * 0.8 + 5, Z * 0.8) - 0.5, wz = F.at(X * 0.8, Z * 0.8 + 9) - 0.5
      X += wx * 0.7
      Z += wz * 0.7
      for (let k = 0; k < 8; k++) {
        const d = F.rise(X, Z), rg = 1 - abs(d[0] * 2 - 1)
        dx += d[1] * a * 1.5
        dz += d[2] * a * 1.5
        sum += (a * lerp(d[0], rg * rg, k < 4 ? 0.75 : 0.5)) / (1 + dx * dx + dz * dz)
        ;[X, Z] = [X * 1.64 + Z * 1.2 + 3.1, Z * 1.64 - X * 1.2 + 7.7]
        a *= 0.5
      }
      return y + h * e * scale(x, z) * (0.06 + 2.05 * sum ** 1.25)
    }
    L.peaks = Object.assign(peaks, { x: cx, z: cz, clear, h })
    L.look = { uSnow: new T.Vector4(snow <= 0 ? 1e4 : h * lerp(1.05, 0.1, snow), h * 0.16, 0, 0) }
    if (o.color) L.look.uRock = col(o.color), L.look.uRock2 = col(o.color).multiplyScalar(0.4)
    if (o.moss) L.look.uMoss = col(o.moss)
    this.haze = o.haze ?? 0.4
    if (o.clouds !== 0) this.clouds({ amount: o.clouds ?? 0.5, seed: o.seed })
    return L
  }

  /** Outdoors the sky is blue to violet overhead, whatever the colours of the video are. */
  S_.openSky = function (L) {
    const z = U.uZen.value, h = U.uHor.value, l = max(z.r, z.g, z.b), k = max(h.r, h.g, h.b), w = clamp(L.warm * 1.4)
    z.lerp(new T.Color(0.36, 0.52, 1.12).lerp(new T.Color(0.52, 0.5, 1.0), w).multiplyScalar(l * 1.15), 0.75)
    h.lerp(new T.Color(0.74, 0.88, 1.06).lerp(new T.Color(1.04, 0.72, 0.82), w).multiplyScalar(k), 0.68)
  }

  /** Long soft clouds high up, lit by the sun of the scene. amount 0 to 1 can change over time. */
  S_.clouds = function (o = {}) {
    const m = new T.ShaderMaterial({
      side: T.BackSide, transparent: true, depthWrite: false,
      uniforms: { ...U, uAmt: { value: 0.5 }, uKey: { value: new T.Color() }, uSeed: { value: (o.seed ?? 3) * 1.7 } },
      vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position = p.xyww; }',
      fragmentShader: `varying vec3 vD; uniform float uAmt, uSeed; uniform vec3 uKey; ${NOISE} ${AIR}
        float puff(vec2 u){ vec3 q = vec3(u*vec2(.95,1.45)+uTime*vec2(.012,.004), uSeed); q.xy += (vec2(vn(q*1.6+4.), vn(q*1.6+8.))-.5)*.55; return fbm(q)*.58 + fbm(q*3.3+2.)*.28 + vn(q*12.)*.09 + vn(q*25.)*.05; }
        void main(){ vec3 d = normalize(vD); if (d.y < .015) discard; vec2 u = d.xz/(d.y+.16)*1.15;
          float n = puff(u), a = smoothstep(.70-uAmt*.34, .94-uAmt*.30, n);
          vec3 sd = normalize(uSunDir); float n2 = puff(u - sd.xz*.16);
          float lit = clamp((n-n2)*3.2+.5, 0., 1.), glow = pow(max(dot(d,sd),0.),4.);
          vec3 c = mix(uHor*.55+uZen*.45, uHor*1.12+uKey*vec3(.10,.095,.12), lit) + uKey*glow*.22*(1.-a*.5);
          gl_FragColor = vec4(c, a*.85*smoothstep(.015,.10,d.y)); }`,
    })
    const s = new T.Mesh(new T.SphereGeometry(700, 32, 20), m)
    s.frustumCulled = false
    s.userData.soft = true
    s.amount = o.amount ?? 0.5
    this.scene.add(s)
    this.tick(t => {
      const L = this.lightAt(t)
      m.uniforms.uAmt.value = s.amount
      m.uniforms.uKey.value.setRGB(L.kr, L.kg, L.kb).multiplyScalar(L.key)
      s.visible = s.amount > 0.01
    })
    return s
  }

  /** A forest over the land, as far as the camera sees. gap = metres between the trees, clear = free metres around "at". */
  S_.forest = function (o = {}) {
    const L = this.land(), kinds = { mixed: ['pine', 'pine', 'round'] }[o.kind] ?? [o.kind ?? 'pine']
    const [cx, , cz] = vec(o.at ?? [0, 0]).toArray(), gap = o.gap ?? 2.2, h = o.h ?? 6.5
    const g = this.group({ in: o.in })
    g.userData.soft = true
    this.later.push(() => {
      const F = L.F, fly = this.flight(), clear = o.clear ?? 14, far = o.far ?? (L.peaks ? L.peaks.clear * 1.5 : 75)
      const things = this.standing(), feet = this.feet(), sets = new Map(), n = Math.min(260, ceil(far / gap))
      const line = L.peaks ? L.peaks.h * (o.line ?? 0.3) : 1e4
      let count = 0
      for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) {
        const [a, b, c, e] = spotLuck(i, j, o.seed ?? 12)
        const x = cx + (i + (a - 0.5) * 0.95 + (j & 1) * 0.5) * gap, z = cz + (j + (b - 0.5) * 0.95) * gap, d = hypot(x - cx, z - cz)
        if (d < clear || d > far || count > 6500) continue
        const near = seenFrom(fly, x, z, 3)
        if (near === Infinity || near < 2.2) continue
        // Glades, no tree in the water, on a rock face, above the tree line, on somebody's toes or in the picture.
        const wood = F.sum(x * 0.035 + 7, z * 0.035, 3)
        if (wood < (o.glades ?? 0.36) + 0.1 * smooth(clear + 10, clear, d)) continue
        const y = L.y(x, z)
        if (y > line * (0.75 + 0.5 * F.at(x * 0.09, z * 0.09)) || L.lakes.some(l => l.depth(x, z) > -0.9)) continue
        const steep = hypot(L.y(x + 0.8, z) - y, L.y(x, z + 0.8) - y) / 0.8
        if (steep > 1.15 || L.cliffs.some(k => k.bare(x, z))) continue
        if ((this.roads ?? []).some(r => r.path.some(([a, b], k) => k % 3 === 0 && hypot(x - a, z - b) < r.width / 2 + 1.5)) || things.some(t => abs(x - t[0]) < t[2] + 1 && abs(z - t[1]) < t[3] + 1) || feet.some(p => hypot(x - p[0], z - p[1]) < 1.6)) continue
        if (fly.some(f => {
          const X = x - f.eye.x, Z = z - f.eye.z, k = X * f.dx + Z * f.dz
          return k > 0 && k < f.l + 1 && abs(X * f.dz - Z * f.dx) < f.wide * 0.42 + 0.8
        })) continue
        const kind = kinds[floor(c * kinds.length)], fine = near < 24 ? 2 : near < 62 ? 1 : 0, shade = fine > 0 && fly.some(f => hypot(x - f.look.x, z - f.look.z) < min(46, f.wide * 1.75) * 1.5) ? 1 : 0, key = `${kind},${1 + floor(((e * 97) % 1) * 3)},${fine},${shade}`
        const size = h * (kind === 'pine' ? 1 : 0.8) * (0.62 + 0.62 * e * e + 0.25 * wood) * (L.peaks ? lerp(1, 0.6, clamp(y / line)) : 1)
        if (!sets.has(key)) sets.set(key, [])
        const tone = 0.72 + 0.5 * c
        sets.get(key).push([x, y - 0.08, z, e * 6.28, size, new T.Color(tone * (0.9 + 0.25 * a), tone, tone * (0.85 + 0.2 * b))])
        count++
      }
      for (const [key, list] of sets) {
        const [kind, seed, fine, shade] = key.split(',')
        const m = crowd(treeGeo(kind, Number(seed), Number(fine), o.color ?? GREEN[kind]), list, true, { lean: 0.035, cast: shade > 0 })
        g.add(m)
      }
      g.count = count
    })
    return g
  }

  // ------------------------------------------------ water
  /** Numbers of the light of this moment for the shaders that work without three.js lamps. */
  const daylight = (st, u) => st.tick(t => {
    const L = st.lightAt(t)
    u.uKey.value.setRGB(L.kr, L.kg, L.kb).multiplyScalar(L.key)
    u.uSkyC.value.setRGB(L.sr, L.sg, L.sb).multiplyScalar(L.sky)
    u.uKeyDir.value.set(sin(L.from * DEG) * cos(L.up * DEG), sin(L.up * DEG), cos(L.from * DEG) * cos(L.up * DEG))
  })
  const dayUniforms = () => ({ uKey: { value: new T.Color() }, uSkyC: { value: new T.Color() }, uKeyDir: { value: new T.Vector3(0, 1, 0) } })

  /** A lake that mirrors the world. at = its middle, w and d = how wide and deep it is, level = height of the water (land is 0). ripple can change. */
  S_.lake = function (o = {}) {
    const L = this.land(), F = field(o.seed ?? 21), [cx, , cz] = vec(o.at ?? [0, -12]).toArray(), rx = (o.w ?? 34) / 2, rz = (o.d ?? 24) / 2, level = o.level ?? -0.35
    const small = min(rx, rz)
    // Whoever stands on the ground keeps dry feet: the shore goes around people and things.
    let dry = null
    const shore = (x, z) => {
      dry ??= [...this.standing().filter(b => !b[4]).map(b => [b[0], b[1], b[2] * 0.9, b[3] * 0.9]), ...this.feet().map(p => [p[0], p[1], 0.2, 0.2])]
      let s = open_(x, z)
      for (const c of L.cliffs) s = min(s, hypot(x - c.pool[0], z - c.pool[1]) - c.pool[2])
      if (s < 1.5) for (const b of dry) s = max(s, 1.2 - hypot(max(0, abs(x - b[0]) - b[2]), max(0, abs(z - b[1]) - b[3])) * 0.9)
      return s
    }
    /** Metres to the shore, below 0 in the water. */
    const open_ = (x, z) => {
      const X = (x - cx) / rx, Z = (z - cz) / rz, R = hypot(X, Z)
      if (R > 2.2) return (R - 1) * small
      const l = R || 1
      return (R / (1 + (F.sum((X / l) * 1.5 + 20, (Z / l) * 1.5 + 20, 3) - 0.5) * 0.42) - 1) * small + (F.at(x * 0.5, z * 0.5) - 0.5) * 0.7
    }
    const u = { ...U, ...dayUniforms(), uRip: { value: 1 }, uFall: { value: new T.Vector4(0, 0, 0, 0) }, uDeepC: { value: col(o.color ?? '#1d4a4a') } }
    const m = new T.ShaderMaterial({
      transparent: true, uniforms: u,
      vertexShader: 'attribute float deep; varying float vDeep; varying vec3 vWp; void main(){ vDeep = deep; vWp = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(vWp,1.); }',
      fragmentShader: `varying float vDeep; varying vec3 vWp; uniform sampler2D uRefl; uniform mat4 uReflMat; uniform float uReflOn, uRip; uniform vec3 uJit, uKey, uSkyC, uKeyDir, uDeepC; uniform vec4 uFall; ${NOISE} ${AIR}
        vec2 tilt(vec2 p, float f, float t){ vec3 q = vec3(p*f, t); float a = vn(q); return vec2(vn(q+vec3(.18,0.,0.))-a, vn(q+vec3(0.,.18,0.))-a)*5.5; }
        void main(){
          if (vDeep < .004) discard;
          vec3 v = cameraPosition-vWp; float dist = length(v); v /= dist; vec2 p = vWp.xz; float t = uTime, fp = dist*.0009/max(v.y,.05);
          // Three sheets of small waves crossing each other. Far away they melt into a blur.
          vec2 n = tilt(p*vec2(1.,1.4)+t*vec2(.16,.10), .55, t*.22)*.35 + tilt(p+t*vec2(-.22,.18), 1.7, t*.5)*.30*(1.-smoothstep(.25,.8,fp*1.7)) + tilt(p*vec2(1.,1.3)+t*vec2(.12,-.3), 5.5, t*1.1)*.30*(1.-smoothstep(.06,.2,fp*1.));
          float calm = .35+.65*smoothstep(.35,.65,vn(vec3(p*.13, t*.05)));
          float near = 0., foam = 0.;
          if (uFall.w > .01) { vec2 q = p-uFall.xy; float d = length(q)/uFall.z; near = exp(-d*d*.35)*uFall.w; vec2 dir = q/max(length(q),.01);
            float ring = vn(vec3(d*9.-t*5., atan(q.x,q.y)*2.6, t*.7)); n += dir*(ring-.5)*near*2.2; calm = max(calm, near);
            foam = smoothstep(.62-.42*near,.95-.3*near, ring*.55+fbm(vec3(p*2.2-dir*t*1.6, t*.4))*.65)*smoothstep(.12,.5,near); }
          n *= uRip*calm*.42;
          vec3 N = normalize(vec3(-n.x, 1., -n.y));
          float c = clamp(dot(N,v),0.,1.), F = .02+.98*pow(1.-c,5.);
          vec4 rp = uReflMat*vec4(vWp,1.); vec2 ru = rp.xy/rp.w;
          ru += N.xz*vec2(.17,.62)/(1.+dist*.02) + vec2(uJit.x*.002, uJit.y*.022)*uRip*calm;
          vec3 re = uReflOn > .5 ? cap(texture2D(uRefl, clamp(ru,.002,.998)).rgb, 3.) : airColor(reflect(-v,N));
          vec3 lamp = uKey*max(uKeyDir.y,0.)*.35+uSkyC*.45;
          float clear = exp(-vDeep*2.1);
          vec3 body = uDeepC*uDeepC*2.2*lamp*(1.+.5*clear);
          float glint = pow(max(dot(reflect(-v,N), uKeyDir),0.), 260.)*2.5;
          float edge = smoothstep(.10,.0,abs(vDeep-.05-.03*sin(t*.9+vn(vec3(p*.8,1.))*9.)))*smoothstep(.45,.75,vn(vec3(p*3.5,t*.3)))*.35;
          foam = clamp(foam+edge,0.,1.);
          float a = 1.-(1.-F)*clear;
          vec3 col = (re*F + body*(1.-F)*(1.-clear))/max(a,.02) + uKey*glint;
          col = mix(col, (uKey*max(uKeyDir.y,.12)*.8+uSkyC*.5)*.75, foam*.8); a = max(a, foam*.8)*smoothstep(.0,.05,vDeep);
          gl_FragColor = vec4(airMix(col, vWp, 1.), a); }`,
    })
    daylight(this, u)
    const g = this.group({})
    if (o.stones !== false) this.later.push(() => {
      const r = Kit.random(o.seed ?? 21), list = [], fly = this.flight(), things = this.standing(), feet = this.feet()
      for (let k = 0; k < 2600 && list.length < 110; k++) {
        const a = r() * PI * 2, q = 0.7 + 0.6 * r(), i = r(), j = r(), x = cx + cos(a) * rx * q, z = cz + sin(a) * rz * q, s = shore(x, z), near = seenFrom(fly, x, z)
        if (s < -1.1 || s > 0.9 || near > 60 || near < 2.5 || F.at(x * 0.4 + 9, z * 0.4) < 0.45 || L.cliffs.some(c => c.bare(x, z)) || things.some(t => abs(x - t[0]) < t[2] && abs(z - t[1]) < t[3]) || feet.some(p => hypot(x - p[0], z - p[1]) < 0.7)) continue
        const e = 0.1 + 0.4 * i ** 3
        list.push([x, L.y(x, z) + e * 0.12, z, e, j * 6, 1 + floor(i * 9999)])
      }
      if (list.length) this.scene.add(stones(list, L.mat ??= landMat({}), o.seed ?? 21))
    })
    g.userData.soft = true
    g.ripple = o.ripple ?? 1
    this.tick(() => (u.uRip.value = g.ripple))
    L.lakes.push({
      level, x: cx, z: cz, rx, rz, falls: u.uFall.value,
      depth: (x, z) => -shore(x, z),
      bank(x, z, y) {
        const s = shore(x, z)
        if (s > 6) return y
        if (s >= 0) return lerp(level + s * 0.16, y, smooth(0.1, 3.6, s))
        return level - 2.1 * (1 - exp(s * 0.13))
      },
      fill: (pos, idx) => {
        const at = new Map(), P = [], D = [], I = []
        const take = v => {
          if (!at.has(v)) at.set(v, P.length / 3), P.push(pos[v * 3], level, pos[v * 3 + 2]), D.push(level - pos[v * 3 + 1])
          return at.get(v)
        }
        const inside = v => (abs(pos[v * 3] - cx) < rx * 1.6 && abs(pos[v * 3 + 2] - cz) < rz * 1.6 ? level - pos[v * 3 + 1] : -1)
        for (let k = 0; k < idx.length; k += 3) if (max(inside(idx[k]), inside(idx[k + 1]), inside(idx[k + 2])) > 0) I.push(take(idx[k]), take(idx[k + 1]), take(idx[k + 2]))
        const q = new T.BufferGeometry()
        q.setAttribute('position', new T.Float32BufferAttribute(P, 3))
        q.setAttribute('deep', new T.Float32BufferAttribute(D, 1))
        q.setIndex(I)
        const mesh = new T.Mesh(q, m)
        mesh.frustumCulled = false
        g.add(mesh)
        this.mirrors.push(g)
        this.mirror = true
        this.level = level
      },
    })
    return g
  }

  /** A cliff with water falling over it. at = where the water lands, h = how high, w = how wide the water is. The land behind lies as high as the cliff. */
  S_.waterfall = function (o = {}) {
    const L = this.land(), F = field(o.seed ?? 31), [cx, , cz] = vec(o.at ?? [6, -24]).toArray(), h = o.h ?? 11, w = o.w ?? h * 0.2, W2 = (o.width ?? h * 2.3) / 2
    const th = (o.turn ?? 0) * DEG, C = cos(th), S0 = sin(th), foot = () => (L.lakes[0]?.level ?? 0) - 1.4
    const local = (x, z) => [(x - cx) * C - (z - cz) * S0, (x - cx) * S0 + (z - cz) * C]
    const front = x => (F.sum(x * 0.16 + 3, 1.5, 3) - 0.42) * h * 0.42 - h * 0.13 * exp(-((x / (w * 1.15)) ** 2)) - smooth(0.6, 1.08, abs(x) / W2) ** 2 * h * 1.1 - 0.4
    const lip = front(0) - h * 0.05
    const top = x => h * (1 + 0.34 * (F.sum(x * 0.2 + 9, 4.2, 3) - 0.45) * smooth(0, w * 2, abs(x)) - 0.07 * exp(-((x / (w * 0.8)) ** 2))) * (1 - 0.3 * smooth(0.65, 1.1, abs(x) / W2))
    L.cliffs.push({
      pool: [cx + S0 * (lip + 2), cz + C * (lip + 2), w * 1.9 + 1],
      top(X, Z, y) {
        const [x, z] = local(X, Z)
        if (abs(x) > W2 * 1.3 || z > 4 || z < -45) return y
        const back = front(x) - 1.6 - z, k = smooth(0, 2.2, back) * (1 - smooth(0.86, 1.25, abs(x) / W2)) * (1 - smooth(16, 42, back))
        return k > 0 ? lerp(y, max(y, top(x) - 0.25 + back * 0.05 + (F.sum(x * 0.3, z * 0.3, 2) - 0.5) * 1.2 * smooth(3, 7, back)), k) : y
      },
      bare: (X, Z) => {
        const [x, z] = local(X, Z)
        return abs(x) < W2 * 1.12 && z < 5 && (z > front(x) - 3.4 || (abs(x) < w * 1.2 && z > front(x) - 9))
      },
    })
    const g = this.place(new T.Group(), { at: [cx, 0, cz], turn: o.turn })
    g.userData.soft = true
    g.power = o.power ?? 1
    this.later.push(() => {
      // The rock wall: a sheet of points pushed in and out by layers of numbers, folded back over the top.
      const nu = 250, nv = 120, cap = 12, y0 = foot(), pos = [], idx = []
      for (let j = 0; j <= nv + cap; j++) for (let i = 0; i <= nu; i++) {
        const x = ((i / nu) * 2 - 1) * W2 * 1.06, v = min(1, j / nv), over = max(0, j - nv) / cap, H1 = top(x), y = lerp(y0, H1, v)
        const calm = 1 - 0.75 * exp(-((x / (w * 0.95)) ** 2)), wx = x + (F.at(x * 0.9, y * 0.6) - 0.5) * 0.5, wy = y + (F.at(x * 0.7 + 9, y * 0.8) - 0.5) * 0.5
        const ribs = (F.sum(x * 0.42, y * 0.05 + 2, 3) - 0.5) * h * 0.34 + F.crag(wx * 0.34, wy * 0.16) * h * 0.16
        const chips = F.crag(wx * 0.8, wy * 0.42 + 40) * 0.8 + F.crag(wx * 1.9, wy * 1.2 + 90) * 0.5 + F.crag(wx * 4.3, wy * 3.1 + 150) * 0.2 + (F.sum(x * 3.1, y * 2.6, 3) - 0.5) * 0.3
        const lean = -v * h * 0.05 - (1 - (1 - v) ** 3) * 0.15, round = 1 - over
        const side = smooth(0.6, 1.08, abs(x) / W2) * Math.sign(x) * 0.5
        const push = (ribs + chips) * calm * lerp(1, 0.55, v ** 6) * round
        const z = front(x) + lean + push - over * 5.5
        pos.push(x + side * push, y + (F.sum(x * 0.9, 77, 2) - 0.5) * 1.1 * v ** 8 * (1 - over * 0.8) + 0.14 * sin(over * PI) + over * 0.1, z)
      }
      const n = nu + 1
      for (let j = 0; j < nv + cap; j++) for (let i = 0; i < nu; i++) { const a = j * n + i; idx.push(a, a + 1, a + n + 1, a, a + n + 1, a + n) }
      const q = new T.BufferGeometry()
      q.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
      q.setIndex(idx)
      q.computeVertexNormals()
      g.add(solid(asLand(q, 0.35), (L.mat ??= landMat({}))))
      const lake = L.lakes[0]
      if (lake) lake.falls.set(cx + S0 * (lip + 1), cz + C * (lip + 1), w * 1.1, 1)
      const r = Kit.random(o.seed ?? 31), list = []
      for (let k = 0; k < 9; k++) {
        const side = k % 2 ? 1 : -1, x = side * w * (0.75 + 1.5 * r()), z = lip + 0.9 + 1.6 * r(), e = 0.25 + 0.5 * r() ** 2
        list.push([x, (lake?.level ?? 0) - e * 0.1, z, e, r() * 6])
      }
      g.add(stones(list, L.mat, 7))
    })
    // The water: a sheet that leaves the edge, falls faster and faster and frays at the sides.
    const u = { ...U, ...dayUniforms(), uK: { value: 1 }, uH: { value: h } }
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u,
      vertexShader: 'varying vec2 vUv; varying vec3 vWp; void main(){ vUv = uv; vWp = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(vWp,1.); }',
      fragmentShader: `varying vec2 vUv; varying vec3 vWp; uniform float uK, uH; uniform vec3 uKey, uSkyC, uKeyDir; ${NOISE} ${AIR}
        void main(){ float x = vUv.x*2.-1., s = sqrt(max(vUv.y,0.)); // s runs like the time a drop has been falling
          float T_ = s*uH*.55 - uTime*2.6, wob = vn(vec3(x*2.,T_*.35,1.))-.5;
          float a1 = vn(vec3((x+wob*.12)*13., T_*1.1, 2.)), a2 = vn(vec3((x+wob*.2)*31., T_*1.9, 5.)), a3 = vn(vec3(x*70., T_*3.4, 8.)), big = vn(vec3(x*4.5, T_*.6, 4.));
          float st = a1*.38+a2*.30+a3*.16+big*.30;
          float edge = 1.-smoothstep(.62+.3*big, 1.02, abs(x)+(a1-.5)*.35*s);
          float a = edge*mix(.95, smoothstep(.34,.70,st), smoothstep(.02,.45,s)*.92)*uK;
          float lit = .34+.86*smoothstep(.32,.80,st);
          vec3 c = (uKey*(.16+.22*max(uKeyDir.z,0.)) + uSkyC*.36 + uHor*.45)*lit*mix(vec3(.82,.92,1.), vec3(1.), lit*.6);
          a *= mix(1., .0, smoothstep(.93,1.,vUv.y)*.7);
          gl_FragColor = vec4(airMix(c, vWp, 1.), clamp(a,0.,1.)*.94); }`,
    })
    daylight(this, u)
    this.later.push(() => {
      const nx = 10, ny = 46, pos = [], uv = [], idx = [], y0 = (L.lakes[0]?.level ?? 0) - 0.05, y1 = top(0) + 0.12
      for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
        const x = (i / nx) * 2 - 1, f = max(0, j - 5) / (ny - 5), lead = max(0, 5 - j) / 5, half = w * 0.5 * lerp(0.82, 1.35, f ** 0.7)
        pos.push(x * half, lerp(y1, y0, f) + lead * 0.12 - (lead ? 0 : 0), lip + 0.75 - lead * 2.6 + sqrt(f) * h * 0.075 - x * x * 0.35 + (F.at(x * 2 + 5, f * 2) - 0.5) * 0.5)
        uv.push(i / nx, lead ? 0 : f)
      }
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; idx.push(a, a + nx + 1, a + nx + 2, a, a + nx + 2, a + 1) }
      const q = new T.BufferGeometry()
      q.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
      q.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
      q.setIndex(idx)
      const mesh = new T.Mesh(q, m)
      mesh.renderOrder = 2
      g.add(mesh)
    })
    // Spray where it lands.
    const spray = this.puffs({ in: g, at: [0, (o.level ?? -0.2), lip + h * 0.12], w: w * 1.7, h: h * 0.2, count: 44, size: w * 0.5, seed: 3, power: 0.42 })
    this.tick(() => ((u.uK.value = g.power), (spray.amount = g.power)))
    return g
  }

  /** Soft clouds of spray or mist that keep rising from a spot. */
  S_.puffs = function (o = {}) {
    const n = o.count ?? 20, r = Kit.random(o.seed ?? 2), quad = new T.PlaneGeometry(1, 1), q = new T.InstancedBufferGeometry(), A = new Float32Array(n * 4)
    q.index = quad.index
    q.setAttribute('position', quad.attributes.position)
    for (let k = 0; k < n; k++) A.set([r() * 2 - 1, r(), r() * 2 - 1, r()], k * 4)
    q.setAttribute('a', new T.InstancedBufferAttribute(A, 4))
    q.instanceCount = n
    const u = { ...U, ...dayUniforms(), uBox: { value: new T.Vector3(o.w ?? 2, o.h ?? 2, o.size ?? 1) }, uAmt: { value: 1 } }
    const m = new T.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: u,
      vertexShader: `attribute vec4 a; uniform vec3 uBox; uniform float uTime; varying vec2 vQ; varying float vA; varying vec3 vWp; varying float vS;
        void main(){ float life = fract(a.w + uTime*(.10+.07*a.y)); vec3 c = vec3(a.x*uBox.x*.5*(1.+life), life*life*uBox.y + uBox.z*.3, a.z*uBox.x*.32 + life*uBox.x*.3);
          float s = uBox.z*(.7+1.5*life); vec4 w = modelMatrix*vec4(c,1.); vec4 v = viewMatrix*w; v.xy += position.xy*s*2.; vQ = position.xy*2.; vA = smoothstep(0.,.15,life)*(1.-life); vWp = w.xyz; vS = a.w*40.; gl_Position = projectionMatrix*v; }`,
      fragmentShader: `varying vec2 vQ; varying float vA, vS; varying vec3 vWp; uniform vec3 uKey, uSkyC; uniform float uAmt; ${NOISE} ${AIR}
        void main(){ float d = length(vQ), a = smoothstep(1.,.1,d); a *= a*(.35+.9*fbm(vec3(vQ*1.6+vS, uTime*.25+vS)))*vA*uAmt;
          vec3 c = uKey*.24+uSkyC*.4+uHor*.6; gl_FragColor = vec4(airMix(c, vWp, 1.), a); }`,
    })
    daylight(this, u)
    const mesh = new T.Mesh(q, m)
    mesh.frustumCulled = false
    mesh.renderOrder = 4
    const g = this.group(o)
    g.userData.soft = true
    g.add(mesh)
    g.amount = o.power ?? 1
    this.tick(() => ((u.uAmt.value = g.amount * (o.power ?? 1)), (mesh.visible = g.amount > 0.01)))
    return g
  }
  /** Mist lying on the ground and on the water. amount 0 to 1, h = metres it reaches up. w.to(mist, { amount: 0 }, at, 3) clears it. */
  S_.mist = function (o = {}) { return (this.fog = { amount: o.amount ?? 0.5, h: o.h ?? 2.2 }) }

  // ------------------------------------------------ meadow and flowers
  /** A few blades of grass of height 1. */
  const tuftGeo = (seed, fine) => {
    const r = Kit.random(seed * 13 + 1), S = new Sprout(), low = new T.Color('#2f4018'), high = new T.Color('#7e9550'), dry = new T.Color('#c0ad68')
    for (let b = 0; b < [4, 7][fine]; b++) {
      const a = r() * PI * 2, d = r() ** 0.5 * 0.34, h = 0.55 + 0.5 * r(), w = [0.034, 0.0125][fine] * (0.8 + 0.5 * r()), lean = 0.12 + 0.34 * r(), la = a + (r() - 0.5) * 2.4, steps = [2, 4][fine]
      const X = cos(a) * d, Z = sin(a) * d, lx = cos(la), lz = sin(la), fx = -sin(la + r() - 0.5), fz = cos(la + r() - 0.5), tip = high.clone().lerp(dry, r() ** 3 * 0.9)
      let last = null
      for (let q = 0; q <= steps; q++) {
        const u = q / steps, k = lean * u * u, y = h * (u - 0.22 * lean * u * u * 2), c = low.clone().lerp(tip, u ** 0.8), hid = lerp(0.22, 1, min(1, u * 1.35)), W0 = w * (1 - u ** 2.2) * (u ? 1 : 0.7)
        const p = [X + lx * k, y, Z + lz * k], n = s => [lx * 0.3 + fx * s * 0.55, 0.85, lz * 0.3 + fz * s * 0.55], sw = [0.11 * u ** 1.6, 0.48 * u, 1, hid]
        if (q === steps) S.tri(last[0], last[1], S.v(p, n(0), c, PLAIN, sw))
        else {
          const row = [-1, 1].map(s => S.v([p[0] + fx * W0 * s, p[1], p[2] + fz * W0 * s], n(s), c, PLAIN, sw))
          if (last) S.quad(last[0], last[1], row[1], row[0])
          last = row
        }
      }
    }
    return S.geo()
  }
  const FLOWER = {
    // Heights are 1; a daisy is half a metre, a lupin about one metre.
    daisy(color) {
      const S = new Sprout(), c = col(color ?? '#f6f3ea'), y = col('#e9a21c'), g = col('#5d7a36'), sw = [0.09, 0.7, 0, 1]
      S.stalk([[0, 0, 0], [0.03, 0.5, 0.02], [0.02, 1, 0.05]], () => 0.008, g, { n: 4, sway: u => 0.09 * u * u, dark: u => lerp(0.3, 1, u) })
      const N = 15, at = (a, d, h) => [0.02 + cos(a) * d, 1 + h, 0.05 + sin(a) * d]
      for (let k = 0; k < N; k++) {
        const a = (k / N) * PI * 2, w = 0.2, h = k % 2 ? 0.006 : 0, t = c.clone().multiplyScalar(0.9 + 0.1 * (k % 3))
        const id = [[a - w * 0.5, 0.018, 0], [a + w * 0.5, 0.018, 0], [a + w, 0.06, 0.01], [a - w, 0.06, 0.01], [a + w * 0.55, 0.08, 0.004], [a - w * 0.55, 0.08, 0.004]].map(([b, d, e]) => S.v(at(b, d, e + h), [cos(b) * 0.35, 1, sin(b) * 0.35], t, PLAIN, sw))
        S.quad(id[0], id[1], id[2], id[3])
        S.quad(id[3], id[2], id[4], id[5])
      }
      const mid = S.v([0.02, 1.024, 0.05], [0, 1, 0], y.clone().multiplyScalar(1.15), PLAIN, [0.09, 0.2, 0, 1]), ring = []
      for (let k = 0; k < 9; k++) ring.push(S.v(at((k / 9) * PI * 2, 0.026, 0.009), [cos((k / 9) * PI * 2), 0.6, sin((k / 9) * PI * 2)], y.clone().multiplyScalar(0.8), PLAIN, [0.09, 0.2, 0, 0.9]))
      for (let k = 0; k < 9; k++) S.tri(mid, ring[k], ring[(k + 1) % 9])
      return S.geo()
    },
    poppy(color) {
      const S = new Sprout(), c = col(color ?? '#d8402c'), g = col('#5d7a36'), dark = col('#1c1418')
      S.stalk([[0, 0, 0], [0.02, 0.5, 0.03], [0.05, 0.98, 0.02]], () => 0.008, g, { n: 4, sway: u => 0.11 * u * u, dark: u => lerp(0.3, 1, u) })
      for (let k = 0; k < 5; k++) {
        const a = k * 1.2566 + (k % 2) * 0.12, rows = [0, 0.4, 0.75, 1].map(u => [-1, 0, 1].map(s => {
          const w = s * 0.72 * sin(min(1, u * 1.15 + 0.12) * PI * 0.62), d = 0.012 + 0.092 * u ** 0.8 * (1 - 0.08 * abs(s)), h = 0.016 + 0.06 * u ** 1.7 + abs(s) * 0.012
          return S.v([0.05 + cos(a + w) * d, 0.98 + h, 0.02 + sin(a + w) * d], [cos(a + w) * -0.4, 0.9, sin(a + w) * -0.4], c.clone().multiplyScalar(lerp(0.45, 1.08, u)), PLAIN, [0.11, 0.85, 0, 1])
        }))
        for (let q = 0; q < 3; q++) for (let s = 0; s < 2; s++) S.quad(rows[q][s], rows[q][s + 1], rows[q + 1][s + 1], rows[q + 1][s])
      }
      S.stalk([[0.05, 0.98, 0.02], [0.05, 1.035, 0.02], [0.05, 1.045, 0.02]], u => 0.02 * (1 - u ** 4), dark, { n: 7, sway: () => 0.11 })
      return S.geo()
    },
    lupin(color, seed = 1) {
      const S = new Sprout(), r = Kit.random(seed * 7 + 2), c = col(color ?? '#7a55dd'), pale = c.clone().lerp(col('#fbe9f4'), 0.55), bud = c.clone().lerp(col('#8fa35c'), 0.6), g = col('#5b7a3a')
      S.stalk([[0, 0, 0], [0.01, 0.4, 0.01], [0, 0.99, 0]], u => 0.012 * (1 - 0.6 * u), g, { n: 5, sway: u => 0.1 * u * u, dark: u => lerp(0.35, 0.8, u) })
      const N = 24
      for (let k = 0; k < N; k++) {
        const f = k / (N - 1), y = lerp(0.36, 0.985, f), R = 0.062 * (1 - f) ** 0.62 + 0.009, m = f > 0.85 ? 5 : 8, sz = lerp(0.034, 0.011, f ** 1.3)
        for (let b = 0; b < m; b++) {
          const a = ((b + (k % 2) * 0.5) / m) * PI * 2 + r() * 0.2, ca = cos(a), sa = sin(a), n = [ca, 0.35, sa], sw = [0.1 * y * y, 0.75, 0, 0.72 + 0.28 * r()]
          const t = (f > 0.8 ? bud.clone().lerp(c, (1 - f) * 4) : c.clone().lerp(pale, r() * 0.35)).multiplyScalar(0.8 + r() * 0.4), P = (o_, u, s) => [ca * (R + o_) - sa * s, y + u, sa * (R + o_) + ca * s]
          // One bloom: two halves of a plump keel and a lighter sail standing up behind it.
          const tip = S.v(P(sz * 1.15, -sz * 0.15, 0), [ca, -0.1, sa], t, PLAIN, sw), l = S.v(P(sz * 0.3, sz * 0.1, -sz * 0.62), [ca + sa, 0.2, sa - ca], t, PLAIN, sw), q = S.v(P(sz * 0.3, sz * 0.1, sz * 0.62), [ca - sa, 0.2, sa + ca], t, PLAIN, sw)
          const up = S.v(P(sz * 0.62, sz * 0.75, 0), n, t.clone().lerp(pale, 0.55), PLAIN, sw), dn = S.v(P(-sz * 0.2, -sz * 0.75, 0), [ca, -0.9, sa], t.clone().multiplyScalar(0.55), PLAIN, sw), bk = S.v(P(-sz * 0.35, sz * 0.8, 0), [0, 1, 0], t, PLAIN, sw)
          S.tri(tip, q, up)
          S.tri(tip, up, l)
          S.tri(tip, l, dn)
          S.tri(tip, dn, q)
          S.tri(up, q, bk)
          S.tri(up, bk, l)
        }
      }
      for (let k = 0; k < 9; k++) {
        const a = k * 2.4 + r(), y = 0.1 + 0.26 * (k / 9), d = 0.13 + 0.06 * r(), s = 0.085 + 0.03 * r(), x = cos(a) * d, z = sin(a) * d
        S.stalk([[0, y - 0.05, 0], [x * 0.6, y + 0.01, z * 0.6], [x, y + 0.02, z]], () => 0.004, g, { n: 3, sway: () => 0.02, dark: () => 0.5 })
        S.quad(...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => S.v([x + i * s, y + 0.02 + (i * cos(a) + j * sin(a)) * s * -0.3, z + j * s], [cos(a) * 0.3, 1, sin(a) * 0.3], g.clone().multiplyScalar(0.8 + 0.4 * (k / 9)), [0.625 + i * 0.121, 0.625 + j * 0.121], [0.03, 0.5, 1, lerp(0.4, 0.9, k / 9)])))
      }
      return S.geo()
    },
  }
  const LUPINS = ['#6d4fe0', '#b04fc0', '#ea7fb0', '#5561dc']
  const FLOWERS = new Map()
  const flowerGeo = (kind, color, seed = 1) => {
    const key = [kind, color, seed].join()
    if (!FLOWERS.has(key)) FLOWERS.set(key, FLOWER[kind](color, seed))
    return FLOWERS.get(key)
  }
  const TALL = { daisy: 0.42, poppy: 0.5, lupin: 1.05 }
  /** Flowers growing in a clump: kind "daisy", "poppy" or "lupin", r = how far it spreads. count 1 is one flower a person can take. */
  S_.wildflowers = function (o = {}) {
    this.breeze()
    const kind = FLOWER[o.kind] ? o.kind : 'daisy', r = Kit.random(o.seed ?? 3), n = o.count ?? (kind === 'lupin' ? 9 : 16), R = o.r ?? (kind === 'lupin' ? 0.55 : 0.7), h = o.h ?? TALL[kind]
    const g = this.group({ ...o, size: undefined }), y = (o.at?.length ?? 2) === 3 ? null : this.land_
    g.userData.soft = true
    const colors = [].concat(o.color ?? (kind === 'lupin' ? LUPINS.slice((o.seed ?? 3) % 2, ((o.seed ?? 3) % 2) + 3) : [undefined]))
    if (n === 1) {
      const h1 = h * 0.85, q = flowerGeo(kind, colors[0]).clone().scale(h1, h1, h1)
      // In a hand it hardly bends.
      const sw = q.attributes.sway
      for (let k = 0; k < sw.count; k++) sw.setX(k, sw.getX(k) * 0.15)
      g.add(crowd(q, [[0, 0, 0, 0, 1]], kind === 'lupin'))
      g.children[0].castShadow = true
      return Object.assign(g, { grip: { kind: 'wrap', at: [0, h1 * 0.5, 0], along: 'y' } })
    }
    const build = () => {
      const sets = colors.map(() => [])
      for (let k = 0; k < n; k++) {
        const a = k * 2.39996 + r(), d = R * sqrt((k + 0.3) / n) * (0.8 + 0.4 * r()), x = cos(a) * d, z = sin(a) * d, s = 0.86 + 0.24 * r()
        sets[k % colors.length].push([x, y && !o.in ? y.y(g.position.x + x, g.position.z + z) - 0.02 - g.position.y : 0, z, r() * 6.28, h * (o.size ?? 1) * (0.68 + 0.42 * r()), new T.Color(s, s, s)])
      }
      sets.forEach((list, k) => list.length && g.add(crowd(flowerGeo(kind, colors[k], 1 + (k % 2)), list, kind === 'lupin', { lean: 0.12 })))
    }
    y ? this.later.push(build) : build()
    return g
  }
  /** Grass by the ten thousand, moving in the wind. Without "r" it covers all the land the camera sees. flowers: "daisy poppy lupin". */
  S_.meadow = function (o = {}) {
    const L = [undefined, null, false, 'grass'].includes(this.o.floor) || this.land_ ? this.land() : null
    this.breeze()
    const g = this.group({})
    g.userData.soft = true
    const [cx, , cz] = vec(o.at ?? [0, 0]).toArray(), R = o.r ?? Infinity, h = o.h ?? 0.34, thick = o.amount ?? 1
    this.later.push(() => {
      const F = field(o.seed ?? 8), fly = this.flight(), things = this.standing(), feet = this.feet(), y = L ? L.y : () => 0
      const tint = o.color ? col(o.color) : null
      const onRoad = (x, z, m) => (this.roads ?? []).some(r => r.path.some(([a, b]) => hypot(x - a, z - b) < r.width / 2 + 0.24 + m + 0.4 * F.at(x * 1.9, z * 1.9)))
      // Around a house the grass follows its real outline, not the box it fits in, and the edge is never a straight line.
      const inside = (x, z, t, m) => {
        const e = m - 0.34 * F.at(x * 2.1 + 7, z * 2.1)
        if (!(abs(x - t[0]) < t[2] * 0.92 + e && abs(z - t[1]) < t[3] * 0.92 + e)) return false
        const M = this.map
        return !M || !this.people.some(p => hypot(p.position.x - x, p.position.z - z) < 7) || this.topNear(x, z, 0.7, 0.03, null, 0.14) !== null
      }
      const free = (x, z, m = 0) => !things.some(t => inside(x, z, t, m)) && !onRoad(x, z, m) && !(L && (L.lakes.some(l => l.depth(x, z) > -0.45 - 0.5 * F.at(x * 1.3, z * 1.3)) || L.cliffs.some(k => k.bare(x, z))))
      const x0 = min(...fly.map(f => f.eye.x)), x1 = max(...fly.map(f => f.eye.x)), z0 = min(...fly.map(f => f.eye.z)), z1 = max(...fly.map(f => f.eye.z))
      const low = min(...fly.map(f => f.eye.y))
      // Close to the camera thin blades side by side, further away broader ones further apart.
      for (const [a, b, step, grow, fine] of [[0, 6.5, 0.1, 1, 1], [5.5, 17, 0.2, 1.15, 1], [15, 48, 0.42, 1.5, 0]]) {
        const sets = [[], [], []], gap = step / sqrt(clamp(thick, 0.05, 2))
        for (let z = floor((z0 - b) / gap); z <= (z1 + b) / gap; z++) for (let x = floor((x0 - b) / gap); x <= (x1 + b) / gap; x++) {
          const [i, j, k] = spotLuck(x, z, (o.seed ?? 8) + b), X = (x + i) * gap, Z = (z + j) * gap
          if (hypot(X - cx, Z - cz) > R * (0.85 + 0.3 * F.at(X * 0.8, Z * 0.8))) continue
          const near = seenFrom(fly, X, Z, 0.5, true)
          if (near < a + k * (b > 10 ? 1.4 : 0) || near > b - k * 1.2 || near < 0.35 || !free(X, Z)) continue
          let s = h * grow * (0.55 + 0.75 * F.sum(X * 0.35, Z * 0.35, 3)) * (0.8 + 0.4 * k)
          for (const p of feet) {
            const d = hypot(X - p[0], Z - p[1])
            if (d < 0.6) s *= lerp(0.35, 1, smooth(0.12, 0.6, d))
          }
          // Too close to the lens a blade would be a green wall.
          s *= smooth(0.15, low < 0.8 ? 1.5 : 0.6, near)
          const v = 0.72 + 0.5 * F.sum(X * 0.16 + 4, Z * 0.16, 2), c = new T.Color(v * (0.92 + 0.2 * i), v, v * (0.9 + 0.15 * j))
          if (tint) c.multiply(tint).multiplyScalar(2.4)
          sets[floor(k * 2.999)].push([X, y(X, Z) - 0.015, Z, i * 6.28 * 7, s, c])
        }
        sets.forEach((list, q) => list.length && g.add(crowd((g.tufts ??= {})[q + fine * 3] ??= tuftGeo(q + 1 + fine * 3, fine), list, false, { cast: false })))
      }
      // The water does not need every blade.
      if (this.mirror) this.mirrors.push(g)
      const kinds = String(o.flowers ?? 'daisy').split(/[\s,]+/).filter(k => FLOWER[k])
      for (const kind of kinds) {
        if (kind === 'lupin') continue
        const list = [], step = 0.21 / sqrt(clamp(thick, 0.1, 2)), far = 15
        for (let z = floor((z0 - far) / step); z <= (z1 + far) / step; z++) for (let x = floor((x0 - far) / step); x <= (x1 + far) / step; x++) {
          const [i, j, k, q] = spotLuck(x, z, kind.length * 31 + (o.seed ?? 8)), X = (x + i) * step, Z = (z + j) * step
          if (k > 0.55 || F.sum(X * 0.5 + (kind === 'poppy' ? 30 : 0), Z * 0.5, 2) < 0.535 + 0.12 * k) continue
          const near = seenFrom(fly, X, Z, 0.2, true)
          if (near < 0.8 || near > far * (0.6 + 0.4 * q) || hypot(X - cx, Z - cz) > R || !free(X, Z, 0.05) || feet.some(p => hypot(X - p[0], Z - p[1]) < 0.22)) continue
          const s = 0.88 + 0.2 * j
          list.push([X, y(X, Z) - 0.02, Z, q * 6.28, max(h * 1.12, TALL[kind] * 0.8) * (0.75 + 0.45 * i), new T.Color(s, s, s)])
        }
        if (list.length) g.add(crowd(flowerGeo(kind), list, false, { lean: 0.22 }))
      }
      // Tall flowers stand in groups at the sides, never in front of the subject. Where two scenes meet in one view they
      // would differ from scene to scene, so there they are planted by hand with w.wildflowers.
      if (kinds.includes('lupin') && !isView(CUTS[this.nr - 1]) && !isView(CUTS[this.nr])) {
        const sets = LUPINS.map(() => []), spots = [], step = 1.5, far = max(...fly.map(f => f.l)) * 1.1 + 2
        for (let z = floor((z0 - far) / step); z <= (z1 + far) / step; z++) for (let x = floor((x0 - far) / step); x <= (x1 + far) / step; x++) {
          const luck = spotLuck(x, z, 5 + (o.seed ?? 8)), X = (x + luck[0]) * step, Z = (z + luck[1]) * step, near = seenFrom(fly, X, Z, 0.4)
          if (near < 1.9 || near > far || !free(X, Z, 0.3) || hypot(X - cx, Z - cz) > R || feet.some(p => hypot(X - p[0], Z - p[1]) < 0.8)) continue
          if (fly.some(f => { const x = X - f.eye.x, z = Z - f.eye.z, a = x * f.dx + z * f.dz; return a > 0 && a < f.l + 0.5 && abs(x * f.dz - z * f.dx) < f.wide * 0.24 * (0.4 + (0.6 * a) / f.l) })) continue
          spots.push([X, Z, luck[2], luck[3], luck[3] * 0.7 + F.sum(X * 0.3 + 60, Z * 0.3, 2) - near * 0.012])
        }
        spots.sort((a, b) => b[4] - a[4]).slice(0, 11).forEach(([X, Z, a0, b0]) => {
          const r = Kit.random(floor(a0 * 1e6) + 1), hue = floor(b0 * 97) % 4, n = 4 + floor(r() * 7)
          for (let q = 0; q < n; q++) {
            const a = q * 2.4 + r(), e = 0.42 * sqrt(q / n) * (0.8 + 0.6 * r()), s = 0.86 + 0.22 * r(), px = X + cos(a) * e, pz = Z + sin(a) * e
            sets[(hue + (r() > 0.7 ? 1 : 0)) % 4].push([px, y(px, pz) - 0.02, pz, r() * 6.28, (0.7 + 0.36 * r()) * clamp(h * 2.4, 0.7, 1.05), new T.Color(s, s, s)])
          }
        })
        sets.forEach((list, k) => list.length && g.add(crowd(flowerGeo('lupin', LUPINS[k], 1 + (k % 2)), list, true, { lean: 0.1 })))
      }
    })
    return g
  }

  // ------------------------------------------------ stones and wooden things
  /** Stones with broken faces. list: [x, y, z, size, turn] */
  const stones = (list, mat, seed = 1) => {
    const r0 = Kit.random(seed * 5 + 1), F = field(seed + 70), nu = 22, nv = 13, pos = [], idx = [], d = new T.Vector3()
    for (const [x, y, z, s, turn, own] of list) {
      const r = own ? Kit.random(own) : r0
      // Every stone is a ball with a dozen flat cuts.
      const cuts = Array.from({ length: 13 }, () => [new T.Vector3(r() - 0.5, (r() - 0.5) * 0.9, r() - 0.5).normalize(), 0.62 + 0.36 * r()]), base = pos.length / 3
      const sq = [0.85 + 0.5 * r(), 0.52 + 0.3 * r(), 0.8 + 0.4 * r()], c = cos(turn), e = sin(turn)
      for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
        const a = ((i % nu) / nu) * PI * 2, b = (j / nv) * PI
        d.set(cos(a) * sin(b), cos(b), sin(a) * sin(b))
        let R = 1.05
        for (const [n, o] of cuts) { const k = d.dot(n); if (k > 0.05) R = min(R, o / k) }
        R = R * (0.96 + 0.1 * F.at(d.x * 3 + seed, d.y * 3 + d.z * 2)) * s
        const X = d.x * R * sq[0], Z = d.z * R * sq[2]
        pos.push(x + X * c + Z * e, y + d.y * R * sq[1], z - X * e + Z * c)
        if (i < nu && j < nv) idx.push(base + j * (nu + 1) + i, base + (j + 1) * (nu + 1) + i + 1, base + (j + 1) * (nu + 1) + i, base + j * (nu + 1) + i, base + j * (nu + 1) + i + 1, base + (j + 1) * (nu + 1) + i + 1)
      }
    }
    const q = new T.BufferGeometry()
    q.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    q.setIndex(idx)
    q.computeVertexNormals()
    const m = solid(asLand(q, 0.7), mat)
    m.userData.soft = true
    return m
  }
  /** Big stones: size = metres across, count and r for a handful lying around "at". */
  S_.rocks = function (o = {}) {
    const g = this.group(o), r = Kit.random(o.seed ?? 6), n = o.count ?? 5, R = o.r ?? (n > 1 ? 1.4 : 0), s = (o.size ?? 0.9) / 2, L = this.land_
    g.scale.setScalar(1)
    g.userData.soft = true
    const build = () => {
      const list = Array.from({ length: n }, (_, k) => {
        const a = k * 2.4 + r(), d = R * sqrt(k / n), x = cos(a) * d, z = sin(a) * d, e = s * (k ? 0.3 + 0.6 * r() : 1)
        return [x, (L && !o.in ? L.y(g.position.x + x, g.position.z + z) - g.position.y : 0) + e * 0.25, z, e, r() * 6]
      })
      g.add(stones(list, L ? (L.mat ??= landMat({})) : (MATS.stone ??= landMat({})), o.seed ?? 6))
    }
    L ? this.later.push(build) : build()
    return g
  }
  /**
   * A log cabin, 5 m wide, its door and windows to the front. glow: light in the windows, open: its door (inwards, into a warm
   * room), smoke: from the chimney. cabin.spot('inside' | 'door' | 'step') is where somebody stands who comes out.
   */
  S_.cabin = function (o = {}) {
    const g = this.group(o), r = Kit.random(o.seed ?? 4), w = o.w ?? 5, d = o.d ?? 4, h = 2.35, R = 0.135, wood = o.color ?? '#5f4231'
    const m = new Model({ color: wood, mat: 'wood' }), tone = k => Kit.shade(wood, (r() - 0.55) * (k ?? 0.3))
    m.box(w + 0.5, 0.5, d + 0.5, { at: [0, 0.0, 0], color: '#6d6a68', mat: 'concrete', r: 0.08 })
    const rows = Math.round(h / (R * 1.86))
    for (let k = 0; k < rows; k++) {
      const y = 0.34 + k * R * 1.86
      for (const s of [-1, 1]) {
        const side = (w + 0.62) / 2 - 0.5
        // The doorway is a real opening.
        if (s > 0 && y < 2.3) for (const e of [-1, 1]) m.cyl(R, side, { at: [e * (0.5 + side / 2), y, d / 2], rot: [0, 0, 90], color: tone(), n: 14, bevel: 0.03 })
        else m.cyl(R, w + 0.62, { at: [0, y, s * (d / 2)], rot: [0, 0, 90], color: tone(), n: 14, bevel: 0.03 })
        m.cyl(R, d + 0.62, { at: [s * (w / 2), y + R * 0.93, 0], rot: [90, 0, 0], color: tone(), n: 14, bevel: 0.03 })
      }
    }
    const top = 0.34 + rows * R * 1.86 - R, rise = d * 0.36, slope = atan2(rise, d / 2 + 0.05), L_ = hypot(rise, d / 2) + 0.55
    // Gables, then rows of shingles, each a little different.
    for (const s of [-1, 1]) m.slab([[-d / 2 - 0.05, 0], [d / 2 + 0.05, 0], [0, rise]], 0.12, { at: [s * (w / 2 - 0.02), top, 0], rot: [0, 90, 0], color: Kit.shade(wood, -0.18), bevel: 0.01 })
    const n = 11, across = Math.round((w + 1.1) / 0.36)
    for (const s of [-1, 1]) {
      m.box(w + 1.04, 0.07, L_, { at: [0, top + rise + 0.03 - (sin(slope) * L_) / 2, s * (cos(slope) * L_) / 2], rot: [s * slope / DEG, 0, 0], color: '#2c211b', r: 0.01 })
      for (let j = 0; j < n; j++) for (let i = 0; i < across; i++) {
        const u = (j + 0.55) / n, x = ((i + 0.5 + (j % 2) * 0.5 - 0.25) / across - 0.5) * (w + 1.1), dd = u * L_, q = 0.36 * (0.9 + 0.08 * r())
        m.add(new T.BoxGeometry(q, 0.035, (L_ / n) * 1.42), { at: [x, top + rise + 0.12 - sin(slope) * dd + 0.012 * r(), s * cos(slope) * dd], rot: [(s * slope) / DEG - s * 3.4, (r() - 0.5) * 1.6, 0], color: Kit.shade(o.roof ?? '#43342b', (r() - 0.5) * 0.3), mat: 'wood' })
      }
    }
    m.cyl(0.09, w + 1.12, { at: [0, top + rise + 0.13, 0], rot: [0, 0, 90], color: '#3a2a20', n: 10 })
    // Chimney of stones.
    for (let k = 0; k < 6; k++) for (const [x, z] of [[-0.17, -0.17], [0.17, -0.17], [-0.17, 0.17], [0.17, 0.17]]) m.box(0.33, 0.24, 0.33, { at: [-w * 0.27 + x, top + rise * 0.55 + k * 0.23, -d * 0.14 + z], color: Kit.shade('#77706a', (r() - 0.5) * 0.4), mat: 'concrete', r: 0.05 })
    m.box(0.78, 0.09, 0.78, { at: [-w * 0.27, top + rise * 0.55 + 1.33, -d * 0.14], color: '#5d5752', mat: 'concrete', r: 0.02 })
    const z = d / 2 + R + 0.02, cream = '#e6dcc6', panes = []
    const window_ = x => {
      for (const s of [-1, 1]) m.box(0.09, 1.02, 0.12, { at: [x + s * 0.5, 1.45, z], color: cream, mat: 'paint', r: 0.012 }).box(1.09, 0.09, 0.12, { at: [x, 1.45 + s * 0.5, z], color: cream, mat: 'paint', r: 0.012 })
      m.box(0.045, 0.94, 0.06, { at: [x, 1.45, z + 0.02], color: cream, mat: 'paint', r: 0.008 }).box(0.94, 0.045, 0.06, { at: [x, 1.45, z + 0.02], color: cream, mat: 'paint', r: 0.008 }).box(1.25, 0.06, 0.2, { at: [x, 0.92, z + 0.04], color: cream, mat: 'paint', r: 0.012 })
      panes.push([x, 1.45, 0.94, 0.94])
    }
    window_(-w * 0.3)
    window_(w * 0.3)
    // The room behind the door: boards, a shelf with cups, a picture.
    const back = d / 2 - 1.75, inn = '#7d5337'
    m.box(2.5, 2.4, 0.06, { at: [0, 1.4, back], color: inn, r: 0 }).box(2.5, 0.06, 1.8, { at: [0, 0.225, d / 2 - 0.85], color: '#6a452f', r: 0 }).box(2.5, 0.06, 1.7, { at: [0, 2.5, d / 2 - 0.95], color: inn, r: 0 })
    for (const e of [-1, 1]) m.box(0.06, 2.4, 1.7, { at: [e * 1.22, 1.4, d / 2 - 0.95], color: Kit.shade(inn, -0.08), r: 0 })
    for (let k = 0; k < 9; k++) m.box(0.012, 2.3, 0.01, { at: [-1.1 + k * 0.275, 1.4, back + 0.034], color: '#4f3322', r: 0 })
    m.box(0.8, 0.035, 0.2, { at: [0.2, 1.62, back + 0.12], color: '#5a3b28', r: 0.005 })
    for (let k = 0; k < 4; k++) m.cyl(0.04, 0.09, { at: [-0.08 + k * 0.18, 1.685, back + 0.12], color: ['cream', 'accent', 'second', 'cream'][k], mat: 'ceramic', n: 18 })
    m.box(0.36, 0.28, 0.02, { at: [0.2, 1.98, back + 0.04], color: '#3a2a20', r: 0.004 }).box(0.3, 0.22, 0.012, { at: [0.2, 1.98, back + 0.052], color: 'second', r: 0.002 })
    const leaf = new T.Group(), D = new Model({ color: o.door ?? '#4f6b4c', mat: 'paint' }).box(0.97, 2.0, 0.055, { at: [0.485, 1.25, 0], r: 0.012 })
    for (let k = 1; k < 5; k++) D.box(0.008, 1.94, 0.004, { at: [k * 0.194, 1.25, 0.028], color: Kit.shade(o.door ?? '#4f6b4c', -0.35), r: 0 })
    for (const y of [0.62, 1.86]) D.box(0.86, 0.1, 0.02, { at: [0.485, y, 0.034], r: 0.006 })
    D.ball(0.034, { at: [0.88, 1.2, 0.07], color: 'steel', mat: 'chrome', detail: 0.5 }).ball(0.034, { at: [0.88, 1.2, -0.07], color: 'steel', mat: 'chrome', detail: 0.5 })
    leaf.add(D.mesh())
    leaf.position.set(-0.485, 0, z - 0.05)
    g.add(leaf)
    for (const s of [-1, 1]) m.box(0.1, 2.1, 0.14, { at: [s * 0.54, 1.29, z], color: cream, mat: 'paint', r: 0.012 }).cyl(0.075, top - 0.1, { at: [s * w * 0.12 + s * 0.35, (top + 0.2) / 2, z + 0.62], color: Kit.shade(wood, -0.1), n: 10 })
    m.box(1.18, 0.1, 0.14, { at: [0, 2.3, z], color: cream, mat: 'paint', r: 0.012 }).box(2.2, 0.16, 1.1, { at: [0, 0.16, z + 0.5], color: '#6b4a34', r: 0.02 })
    g.add(m.mesh())
    const lit = panes.map(([x, y, a, b]) => {
      const q = shine(new T.PlaneGeometry(a, b).translate(x, y, z + 0.004), o.light ?? '#ffb04a', 3)
      g.add(q)
      return q
    })
    const lamp = this.lamp({ at: [0, 1.7, z + 0.5], to: [0, 0, z + 4.5], color: o.light ?? '#ffa850', angle: 62, power: 0, reach: 9, in: g, weight: 1.3 })
    const lantern = shine(new T.SphereGeometry(0.075, 14, 10).translate(0.78, 2.02, z + 0.12), o.light ?? '#ffb04a', 5)
    g.add(lantern)
    const hearth = this.lamp({ at: [0.35, 1.95, d / 2 - 0.75], color: o.light ?? '#ffb260', power: 0, reach: 4.5, in: g, weight: 1.2 })
    g.open = o.open ?? 0
    g.spot = where => { g.updateWorldMatrix(true, false); return g.localToWorld(new T.Vector3(0, where === 'step' ? 0 : 0.24, where === 'inside' ? d / 2 - 0.55 : where === 'step' ? z + 1.55 : z + 0.5)).toArray() }
    g.glow = o.glow ?? 1
    const smoke = o.smoke === 0 ? null : this.puffs({ in: g, at: [-w * 0.27, top + rise * 0.55 + 1.4, -d * 0.14], w: 0.3, h: 2.6, size: 0.3, count: 14, power: 0.35 * (o.smoke ?? 1) })
    this.tick(() => {
      lit.forEach((q, k) => q.set(0.12 + g.glow * (3.6 + 0.6 * k)))
      lantern.set(0.2 + 5 * g.glow)
      lamp.power = 1.3 * g.glow
      leaf.rotation.y = g.open * 104 * DEG
      hearth.power = g.glow * 0.8 * smooth(0, 0.4, g.open)
      if (smoke) smoke.amount = min(1, g.glow + 0.3)
    })
    return this.wall(g)
  }
  /** A wooden jetty. It starts at "at" on the shore and runs l metres towards the back (turn it). lamps: 0 or 1. */
  S_.jetty = function (o = {}) {
    const g = this.group(o), r = Kit.random(o.seed ?? 5), l = o.l ?? 5, w = o.w ?? 1.4, y = o.y ?? 0.1, c = o.color ?? '#8a6a4c', m = new Model({ color: c, mat: 'wood' }), n = Math.round(l / 0.2)
    for (let k = 0; k < n; k++) m.box(w + (r() - 0.5) * 0.07, 0.045, 0.182, { at: [(r() - 0.5) * 0.04, y - 0.022 + (r() - 0.5) * 0.012, -(k + 0.5) * 0.2], rot: [(r() - 0.5) * 1.5, (r() - 0.5) * 1.6, 0], color: Kit.shade(c, (r() - 0.55) * 0.42), r: 0.008 })
    for (const s of [-1, 1]) m.box(0.09, 0.14, l, { at: [s * w * 0.36, y - 0.12, -l / 2], color: Kit.shade(c, -0.35), r: 0.01 })
    const posts = max(2, Math.round(l / 1.7)), ends = []
    for (let k = 0; k <= posts; k++) for (const s of [-1, 1]) {
      const z = -0.25 - (k / posts) * (l - 0.4), tall = k === posts ? 1.05 : 0.22 + 0.12 * r()
      m.cyl(0.075, 2.2 + tall, { at: [s * (w / 2 + 0.05), y + tall - (2.2 + tall) / 2, z], color: Kit.shade(c, -0.3 + (r() - 0.5) * 0.2), n: 12, bevel: 0.02 })
      if (k === posts) ends.push([s * (w / 2 + 0.05), y + tall, z])
    }
    g.add(m.mesh())
    g.glow = o.glow ?? 1
    g.userData.wet = true
    if (o.lamps !== 0) {
      const f = new Model({ color: '#22252b', mat: 'metal' }), bulbs = ends.map(([x, a, z]) => {
        f.cyl(0.085, 0.03, { at: [x, a + 0.02, z], n: 14 }).cyl(0.13, 0.1, { at: [x, a + 0.3, z], r2: 0.02, n: 14 })
        const b = shine(new T.CylinderGeometry(0.066, 0.066, 0.21, 14).translate(x, a + 0.14, z), '#ffc470', 4)
        g.add(b)
        return b
      })
      g.add(f.mesh())
      const lamp = this.lamp({ at: [0, y + 1.3, -l + 0.2], color: '#ffb35c', power: 0, reach: 5, in: g, weight: 0.8 })
      this.tick(() => (bulbs.forEach(b => b.set(0.25 + 4.5 * g.glow)), (lamp.power = 0.35 * g.glow)))
    }
    return g
  }
  S_.hills = function (o = {}) {
    const r = Kit.random(o.seed ?? 9)
    const n = 180, rows = 14, R0 = o.clear ?? 40, h = o.h ?? 14
    const amp = Array.from({ length: 9 }, () => [r() * PI * 2, 0.4 + r()])
    const pos = [], idx = []
    for (let j = 0; j <= rows; j++)
      for (let i = 0; i <= n; i++) {
        const a = (i / n) * PI * 2, f = j / rows
        let y = 0
        amp.forEach(([p, k], q) => (y += (sin(a * (q + 2) + p + f * (q % 3)) * k) / (1 + q * 0.6)))
        const d = R0 + f * 60
        pos.push(sin(a) * d, max(0, h * (0.62 + 0.24 * y) * sin(min(1, f * 1.25) * PI * 0.5) ** 1.5 * (o.sharp ? 0.6 + 0.8 * abs(sin(a * 23 + f * 4)) : 1)) - 0.05, cos(a) * d)
      }
    for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; idx.push(a, a + 1, a + n + 2, a, a + n + 2, a + n + 1) }
    const q = new T.BufferGeometry()
    q.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    q.setIndex(idx)
    q.computeVertexNormals()
    const m = new Model({ color: o.color ?? `#${mix('ground', 'second', 0.5).getHexString()}`, mat: 'leaf' }).add(q).mesh({ two: true, cast: false })
    return this.place(new T.Group().add(m), o)
  }
  S_.stairs = function (o = {}) {
    const n = o.count ?? 8, w = o.w ?? 1.6, rise = o.rise ?? 0.18, run = o.run ?? 0.32
    const m = new Model({ color: o.color ?? 'concrete', mat: 'concrete' })
    // They climb away from the camera, towards -z.
    for (let k = 0; k < n; k++) m.box(w, rise * (k + 1), run, { at: [0, (rise * (k + 1)) / 2, -k * run], r: 0.018 })
    return this.thing(m, o)
  }
  S_.rug = function (o = {}) { return this.thing(new Model().cyl(o.r ?? 1.1, 0.02, { at: [0, 0.018, 0], color: o.color ?? 'accent', mat: 'linen', bevel: 0.008, n: 64 }).ring((o.r ?? 1.1) * 0.82, 0.012, { at: [0, 0.026, 0], rot: [90, 0, 0], color: Kit.shade(o.color ?? 'accent', 0.35), mat: 'linen', n: 8, detail: 1.5 }), o) }
  /** A door on its own in a frame: 'wood' or 'glass'. open 0 to 1. Light can stand behind it (glow). */
  S_.door = function (o = {}) {
    const g = this.group(o)
    const w = o.w ?? 0.95, h = o.h ?? 2.1
    const f = new Model({ color: o.frame ?? 'cream', mat: 'plastic' })
    for (const s of [-1, 1]) f.box(0.1, h + 0.1, 0.18, { at: [s * (w / 2 + 0.05), (h + 0.1) / 2, 0], r: 0.015 })
    f.box(w + 0.2, 0.1, 0.18, { at: [0, h + 0.05, 0], r: 0.015 })
    g.add(f.mesh())
    const hinge = new T.Group()
    hinge.position.set(-w / 2, 0, 0)
    const d = new Model({ color: o.color ?? 'accent', mat: 'plastic' })
    d.box(w - 0.01, h - 0.01, 0.045, { at: [w / 2, h / 2, 0], r: 0.01 })
    for (const s of [-1, 1]) for (const [y, hh] of [[h * 0.27, h * 0.36], [h * 0.73, h * 0.4]]) d.box(w * 0.68, hh, 0.012, { at: [w / 2, y, s * 0.024], r: 0.006, color: Kit.shade(o.color ?? 'accent', -0.08) })
    for (const s of [-1, 1]) d.cyl(0.012, 0.05, { at: [w - 0.09, h * 0.49, s * 0.045], rot: [90, 0, 0], color: 'steel', mat: 'chrome' }).tube([[w - 0.09, h * 0.49, s * 0.068], [w - 0.21, h * 0.49, s * 0.068]], 0.011, { color: 'steel', mat: 'chrome' })
    hinge.add(d.mesh())
    g.add(hinge)
    const back = shine(new T.PlaneGeometry(w, h).translate(0, h / 2, -0.1), o.light ?? '#ffc98a', 1)
    g.add(back)
    const l = this.lamp({ at: [0, h * 0.62, -0.7], to: [0, 0, 2.4], color: o.light ?? '#ffbe78', angle: 33, power: 0, reach: 6, in: g, beam: 0.14, weight: 1.5 })
    g.open = o.open ?? 0
    g.glow = o.glow ?? 1
    // A house door opens inwards, out of the way of whoever stands in front of it.
    const swing = open => (o.swing === 'out' ? -1 : 1) * open * 100 * DEG
    // For a hand: the middle of the handle on one side (1 is the front), when the door is open so far. l goes along it, n away from the door.
    g.touch = (open, side) => {
      const m = new T.Matrix4().compose(hinge.position, spun(swing(open)), new T.Vector3(1, 1, 1)).premultiply(g.matrixWorld)
      return { p: new T.Vector3(w - 0.15, h * 0.49, side * 0.068).applyMatrix4(m), l: new T.Vector3(1, 0, 0).transformDirection(m), n: new T.Vector3(0, 0, side).transformDirection(m), r: 0.011 }
    }
    // In the wall of a room the bright panel is further back, see S_.room.
    const door = { g, w, h, back, lamp: l, frame: o.frame ?? 'cream', light: o.light ?? '#ffc98a' }
    ;(this.doors ??= []).push(door)
    for (const cut of this.rooms ?? []) cut(door)
    this.tick(() => {
      hinge.rotation.y = swing(g.open)
      door.back.visible = g.glow > 0.01
      door.back.set(1.8 * g.glow)
      l.power = 1.8 * g.glow * smooth(0, 0.7, g.open)
    })
    return g
  }
  S_.box = function (o = {}) {
    // A cardboard box. open 0 to 1.
    const g = this.group(o)
    const s = o.w ?? 0.5, h = o.h ?? 0.4, c = o.color ?? '#b98a58'
    const m = new Model({ color: c, mat: 'paper' })
    for (const [x, z, w, d] of [[0, s / 2, s, 0.012], [0, -s / 2, s, 0.012], [s / 2, 0, 0.012, s], [-s / 2, 0, 0.012, s]]) m.box(w, h, d, { at: [x, h / 2, z], r: 0.003 })
    m.box(s, 0.012, s, { at: [0, 0.006, 0], r: 0.002 })
    g.add(m.mesh())
    const flaps = [0, 1, 2, 3].map(k => {
      const a = new T.Group()
      a.rotation.y = (k * PI) / 2
      const b = new T.Group()
      b.position.set(0, h, s / 2)
      b.add(new Model({ color: Kit.shade(c, k % 2 ? 0.05 : 0.1), mat: 'paper' }).box(s * 0.98, 0.01, s / 2, { at: [0, 0.004 + (k % 2) * 0.006, -s / 4], r: 0.002 }).mesh())
      a.add(b)
      g.add(a)
      return b
    })
    g.open = o.open ?? 0
    this.tick(() => flaps.forEach((b, k) => (b.rotation.x = clamp(g.open * 1.3 - (k % 2 ? 0.0 : 0.3)) * 215 * DEG)))
    return g
  }
  S_.ball = function (o = {}) { return this.thing(new Model().ball(o.r ?? 0.3, { at: [0, o.r ?? 0.3, 0], color: o.color ?? 'accent', mat: o.mat ?? 'plastic' }), o) }
  S_.moon = function (o = {}) {
    const g = this.group({ at: o.at ?? [-18, 34, -70], in: o.in })
    const R = o.r ?? 4
    const m = shine(new T.SphereGeometry(R, 40, 28), o.color ?? '#f3ead2', o.power ?? 1.7)
    m.material.onBeforeCompile = null
    g.add(m)
    g.power = o.power ?? 1.7
    this.tick(() => m.set(g.power))
    return g
  }
  Kit.dumbbell = dumbbellModel
  // Things for a hand are remembered, so that none is left hanging in the air.
  for (const what of ['cup', 'bottle', 'glass', 'phone', 'book', 'letter', 'card', 'gift', 'flowers', 'flower', 'plate', 'mic', 'box', 'bag', 'laptop', 'ball', 'dumbbell', 'kettlebell', 'keyring', 'pillow', 'plant']) {
    const make = S_[what]
    S_[what] = function (o = {}, ...more) {
      const g = make.call(this, o, ...more)
      if (what === 'cup' || what === 'glass') g.userData.open = true
      if (what === 'flowers' || what === 'flower') g.userData.falls = true
      this.small.push({ g, what, o })
      return g
    }
  }
  /** What is wrong with a scene, in words. */
  Kit.faults = id => stages.filter(s => !id || s.id === id).flatMap(s => s.faults())
  Kit.POSES = Object.keys(POSES)
  Kit.FACES = Object.keys(FACES)
})()
