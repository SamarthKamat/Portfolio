import { useEffect, useRef } from 'react'

/*
 * Full-page liquid background: a small real-time fluid simulation in WebGL2.
 *
 * Each frame: advect velocity -> add swirl -> remove divergence -> advect dye -> draw.
 * The pointer, taps and scrolling push the fluid; slow drifting emitters keep it
 * alive when nobody is interacting. Without WebGL2 the CSS aurora stays visible.
 */

// Neighbours blend cleanly, so colour changes never pass through a muddy tone.
const PALETTE = ['#06B6D4', '#2563EB', '#7C3AED', '#EC4899', '#F59E0B', '#EC4899', '#7C3AED', '#2563EB'].map((hex) =>
  [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255),
)

const PRESSURE_STEPS = 18
const MAX_STEP = 1 / 30
const SLOW_FRAME_MS = 40
const QUALITY = [
  { sim: 128, dye: 512 },
  { sim: 96, dye: 320 },
  { sim: 64, dye: 192 },
]

const VERTEX = `#version 300 es
out vec2 uv;
void main() {
  uv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0);
}`

const HEAD = `#version 300 es
precision highp float;
precision highp sampler2D;
in vec2 uv;
out vec4 o;
uniform vec2 texel;
`

const SHADERS = {
  // Velocity is stored in screen heights per second.
  advect: `uniform sampler2D velocity, source; uniform float dt, decay, aspect;
    void main() {
      vec2 v = texture(velocity, uv).xy;
      o = texture(source, uv - dt * v / vec2(aspect, 1.0)) / (1.0 + decay * dt);
    }`,
  splat: `uniform sampler2D source; uniform vec2 from, to; uniform vec3 value; uniform float radius, aspect;
    void main() {
      vec2 k = vec2(aspect, 1.0), p = (uv - from) * k, d = (to - from) * k;
      p -= d * clamp(dot(p, d) / max(dot(d, d), 1e-8), 0.0, 1.0);
      o = vec4(texture(source, uv).rgb + value * exp(-dot(p, p) / radius), 1.0);
    }`,
  curl: `uniform sampler2D velocity;
    void main() {
      float l = texture(velocity, uv - vec2(texel.x, 0)).y, r = texture(velocity, uv + vec2(texel.x, 0)).y;
      float b = texture(velocity, uv - vec2(0, texel.y)).x, t = texture(velocity, uv + vec2(0, texel.y)).x;
      o = vec4(0.5 * (r - l - t + b), 0, 0, 1);
    }`,
  swirl: `uniform sampler2D velocity, curlMap; uniform float dt, strength;
    void main() {
      float l = texture(curlMap, uv - vec2(texel.x, 0)).x, r = texture(curlMap, uv + vec2(texel.x, 0)).x;
      float b = texture(curlMap, uv - vec2(0, texel.y)).x, t = texture(curlMap, uv + vec2(0, texel.y)).x;
      vec2 n = vec2(abs(t) - abs(b), abs(l) - abs(r));
      n /= length(n) + 1e-4;
      vec2 v = texture(velocity, uv).xy + n * texture(curlMap, uv).x * strength * dt;
      o = vec4(clamp(v, -3.0, 3.0), 0, 1);
    }`,
  divergence: `uniform sampler2D velocity;
    void main() {
      vec2 c = texture(velocity, uv).xy;
      float l = texture(velocity, uv - vec2(texel.x, 0)).x, r = texture(velocity, uv + vec2(texel.x, 0)).x;
      float b = texture(velocity, uv - vec2(0, texel.y)).y, t = texture(velocity, uv + vec2(0, texel.y)).y;
      if (uv.x < texel.x) l = -c.x;
      if (uv.x > 1.0 - texel.x) r = -c.x;
      if (uv.y < texel.y) b = -c.y;
      if (uv.y > 1.0 - texel.y) t = -c.y;
      o = vec4(0.5 * (r - l + t - b), 0, 0, 1);
    }`,
  pressure: `uniform sampler2D pressureMap, divergenceMap;
    void main() {
      float l = texture(pressureMap, uv - vec2(texel.x, 0)).x, r = texture(pressureMap, uv + vec2(texel.x, 0)).x;
      float b = texture(pressureMap, uv - vec2(0, texel.y)).x, t = texture(pressureMap, uv + vec2(0, texel.y)).x;
      o = vec4(0.25 * (l + r + b + t - texture(divergenceMap, uv).x), 0, 0, 1);
    }`,
  project: `uniform sampler2D pressureMap, velocity;
    void main() {
      float l = texture(pressureMap, uv - vec2(texel.x, 0)).x, r = texture(pressureMap, uv + vec2(texel.x, 0)).x;
      float b = texture(pressureMap, uv - vec2(0, texel.y)).x, t = texture(pressureMap, uv + vec2(0, texel.y)).x;
      o = vec4(texture(velocity, uv).xy - 0.5 * vec2(r - l, t - b), 0, 1);
    }`,
  // Alpha is capped so text on top keeps its contrast; noise hides banding.
  display: `uniform sampler2D dye; uniform float strength, sheen, seed, aspect;
    float density(vec2 p) { vec3 c = texture(dye, p).rgb; return max(c.r, max(c.g, c.b)); }
    void main() {
      vec3 c = max(texture(dye, uv).rgb, 0.0);
      float d = max(c.r, max(c.g, c.b));
      float a = strength * (1.0 - exp(-1.5 * d));
      // Fixed sampling distance keeps the sheen broad and silky at every quality.
      vec2 e = vec2(0.012 / aspect, 0.012);
      vec2 g = vec2(density(uv + vec2(e.x, 0)) - density(uv - vec2(e.x, 0)),
                    density(uv + vec2(0, e.y)) - density(uv - vec2(0, e.y)));
      float light = dot(normalize(vec3(-g * 1.6, 1.0)), normalize(vec3(-0.5, 0.7, 0.6)));
      vec3 hue = c / max(d, 1e-4);
      hue = clamp(hue + sheen * (light - 0.57), 0.0, 1.0);
      float n = fract(sin(dot(gl_FragCoord.xy + seed, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
      o = clamp(vec4(hue * a, a) + n / 255.0, 0.0, 1.0);
      o.rgb = min(o.rgb, o.a);
    }`,
}

function createFluid(canvas) {
  const gl = canvas.getContext('webgl2', {
    alpha: true,
    antialias: false,
    depth: false,
    stencil: false,
    powerPreference: 'low-power',
  })
  if (!gl) return null
  if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return null

  const compile = (type, source) => {
    const shader = gl.createShader(type)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    return shader
  }
  const vertex = compile(gl.VERTEX_SHADER, VERTEX)
  const programs = {}
  for (const [name, body] of Object.entries(SHADERS)) {
    const program = gl.createProgram()
    gl.attachShader(program, vertex)
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, HEAD + body))
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null
    const uniforms = {}
    const count = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS)
    for (let i = 0; i < count; i++) {
      const info = gl.getActiveUniform(program, i)
      uniforms[info.name] = gl.getUniformLocation(program, info.name)
    }
    programs[name] = { program, uniforms }
  }
  gl.bindVertexArray(gl.createVertexArray())

  const createTarget = (width, height) => {
    const texture = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, width, height, 0, gl.RGBA, gl.HALF_FLOAT, null)
    const buffer = gl.createFramebuffer()
    gl.bindFramebuffer(gl.FRAMEBUFFER, buffer)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0)
    return { texture, buffer, width, height }
  }
  const createPair = (width, height) => ({
    read: createTarget(width, height),
    write: createTarget(width, height),
    swap() {
      [this.read, this.write] = [this.write, this.read]
    },
  })
  const freeTarget = (target) => {
    gl.deleteTexture(target.texture)
    gl.deleteFramebuffer(target.buffer)
  }

  // Uniform values: number, vec2/vec3 array, or a target to sample from.
  const draw = (name, target, values) => {
    const { program, uniforms } = programs[name]
    gl.useProgram(program)
    let unit = 0
    for (const [key, value] of Object.entries(values)) {
      const location = uniforms[key]
      if (location === undefined) continue
      if (typeof value === 'number') gl.uniform1f(location, value)
      else if (value.texture) {
        gl.activeTexture(gl.TEXTURE0 + unit)
        gl.bindTexture(gl.TEXTURE_2D, value.texture)
        gl.uniform1i(location, unit++)
      } else gl[`uniform${value.length}fv`](location, value)
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, target ? target.buffer : null)
    gl.viewport(0, 0, target ? target.width : canvas.width, target ? target.height : canvas.height)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  let aspect = 1
  let velocity, pressure, dye, curl, divergence, simTexel

  const free = () => {
    if (!velocity) return
    ;[velocity.read, velocity.write, pressure.read, pressure.write, dye.read, dye.write, curl, divergence].forEach(freeTarget)
  }

  return {
    get aspect() {
      return aspect
    },
    resize(quality) {
      const width = window.innerWidth
      const height = window.innerHeight
      aspect = width / height
      // The fluid is soft, so the canvas never needs full device resolution.
      const scale = Math.min(1, 1280 / Math.max(width, height))
      canvas.width = Math.max(1, Math.round(width * scale))
      canvas.height = Math.max(1, Math.round(height * scale))

      const size = (short) =>
        aspect > 1 ? [Math.round(short * aspect), short] : [short, Math.round(short / aspect)]
      const sim = size(quality.sim)
      const color = size(quality.dye)
      free()
      velocity = createPair(...sim)
      pressure = createPair(...sim)
      curl = createTarget(...sim)
      divergence = createTarget(...sim)
      dye = createPair(...color)
      simTexel = [1 / sim[0], 1 / sim[1]]
    },
    splat(from, to, force, color, radius) {
      draw('splat', velocity.write, { source: velocity.read, from, to, value: [...force, 0], radius, aspect })
      velocity.swap()
      if (!color) return
      draw('splat', dye.write, { source: dye.read, from, to, value: color, radius, aspect })
      dye.swap()
    },
    step(dt) {
      draw('advect', velocity.write, { velocity: velocity.read, source: velocity.read, dt, decay: 0.8, aspect })
      velocity.swap()
      draw('curl', curl, { velocity: velocity.read, texel: simTexel })
      draw('swirl', velocity.write, { velocity: velocity.read, curlMap: curl, texel: simTexel, dt, strength: 1.2 })
      velocity.swap()
      draw('divergence', divergence, { velocity: velocity.read, texel: simTexel })
      for (let i = 0; i < PRESSURE_STEPS; i++) {
        draw('pressure', pressure.write, { pressureMap: pressure.read, divergenceMap: divergence, texel: simTexel })
        pressure.swap()
      }
      draw('project', velocity.write, { pressureMap: pressure.read, velocity: velocity.read, texel: simTexel })
      velocity.swap()
      draw('advect', dye.write, { velocity: velocity.read, source: dye.read, dt, decay: 0.42, aspect })
      dye.swap()
    },
    render(dark) {
      draw('display', null, {
        dye: dye.read,
        aspect,
        strength: dark ? 0.46 : 0.34,
        sheen: dark ? 0.5 : 0.35,
        seed: Math.random() * 100,
      })
    },
  }
}

function paletteAt(position) {
  const index = Math.floor(position) % PALETTE.length
  const next = PALETTE[(index + 1) % PALETTE.length]
  const mix = position - Math.floor(position)
  return PALETTE[index].map((channel, i) => channel + (next[i] - channel) * mix)
}

export default function FluidBackground({ darkMode }) {
  const canvasRef = useRef(null)
  const darkRef = useRef(darkMode)
  const redrawRef = useRef(null)

  useEffect(() => {
    darkRef.current = darkMode
    redrawRef.current?.()
  }, [darkMode])

  useEffect(() => {
    const canvas = canvasRef.current
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)')
    let fluid = null
    let level = window.innerWidth < 768 ? 1 : 0
    let frame = 0
    let last = 0
    let time = Math.random() * 100
    let average = 16
    let sampled = 0
    let pointer = null
    let moves = []
    let scrollY = window.scrollY
    let scrollPush = 0

    // Three emitters wander on slow, never-quite-repeating paths.
    const emitterAt = (i, t) => [
      0.5 + 0.42 * Math.sin(t * (0.23 + i * 0.05) + i * 2.1),
      0.5 + 0.4 * Math.cos(t * (0.31 - i * 0.04) + i * 1.7),
    ]

    const advance = (dt) => {
      for (let i = 0; i < 3; i++) {
        const from = emitterAt(i, time)
        const to = emitterAt(i, time + dt)
        const force = [(to[0] - from[0]) * fluid.aspect * 3, (to[1] - from[1]) * 3]
        const color = paletteAt(time * 0.06 + i * 1.6).map((c) => c * dt * 1.5)
        fluid.splat(from, to, force, color, 0.012)
      }
      time += dt

      for (const { from, to } of moves) {
        const dx = (to[0] - from[0]) * fluid.aspect
        const dy = to[1] - from[1]
        const amount = Math.min(0.35, Math.hypot(dx, dy) * 3)
        fluid.splat(from, to, [dx * 7, dy * 7], paletteAt(time * 0.35).map((c) => c * amount), 0.004)
      }
      moves = []

      if (Math.abs(scrollPush) > 0.001) {
        // Scrolling drags the liquid along with the page.
        const push = Math.max(-0.12, Math.min(0.12, scrollPush))
        fluid.splat([0.05, 0.5], [0.95, 0.5], [0, push], null, 0.15)
        scrollPush = 0
      }
      fluid.step(dt)
    }

    const reset = () => {
      fluid.resize(QUALITY[level])
      sampled = 0
      average = 16
      // Start with colour already in place so the background is never empty.
      for (let i = 0; i < 8; i++) {
        const at = [Math.random(), Math.random()]
        const angle = Math.random() * Math.PI * 2
        const force = [Math.cos(angle) * 0.5, Math.sin(angle) * 0.5]
        fluid.splat(at, at, force, paletteAt(time * 0.06 + i * 0.6).map((c) => c * 0.4), 0.03)
      }
    }

    const loop = (now) => {
      frame = requestAnimationFrame(loop)
      const elapsed = Math.max(0, now - last)
      last = now
      advance(Math.min(MAX_STEP, Math.max(0.001, elapsed / 1000)))
      fluid.render(darkRef.current)

      // Step quality down on devices that cannot keep up.
      if (elapsed < 500) average += (elapsed - average) * 0.05
      if (++sampled > 90 && average > SLOW_FRAME_MS && level < QUALITY.length - 1) {
        level++
        reset()
      } else if (sampled > 90 && average > SLOW_FRAME_MS) {
        // Still too slow at the lowest quality: keep the last frame as a still image.
        stop()
      }
    }

    const stop = () => {
      cancelAnimationFrame(frame)
      frame = 0
    }

    const start = () => {
      stop()
      if (!fluid || document.hidden) return
      if (motion.matches) {
        // Reduced motion: settle the fluid while hidden, then reveal one still frame.
        canvas.style.opacity = '0'
        let steps = 0
        const settle = () => {
          for (let i = 0; i < 3; i++) advance(MAX_STEP)
          steps += 3
          if (steps < 90) {
            frame = requestAnimationFrame(settle)
            return
          }
          frame = 0
          fluid.render(darkRef.current)
          canvas.style.opacity = '1'
        }
        frame = requestAnimationFrame(settle)
        return
      }
      canvas.style.opacity = '1'
      last = performance.now()
      frame = requestAnimationFrame(loop)
    }

    const setup = () => {
      fluid = createFluid(canvas)
      if (!fluid) return
      reset()
      start()
    }

    const position = (event) => [event.clientX / window.innerWidth, 1 - event.clientY / window.innerHeight]
    const onMove = (event) => {
      const to = position(event)
      if (pointer && frame && !motion.matches) {
        const previous = moves[moves.length - 1]
        // Merge events beyond a few per frame so fast mice stay cheap.
        if (moves.length >= 4) previous.to = to
        else moves.push({ from: pointer, to })
      }
      pointer = to
    }
    const onDown = (event) => {
      pointer = position(event)
      if (!frame || motion.matches) return
      for (let i = 0; i < 6; i++) {
        const angle = (i / 6) * Math.PI * 2
        const at = [pointer[0] + (Math.cos(angle) * 0.03) / fluid.aspect, pointer[1] + Math.sin(angle) * 0.03]
        fluid.splat(at, at, [Math.cos(angle) * 0.5, Math.sin(angle) * 0.5], paletteAt(time * 0.35 + i * 0.3).map((c) => c * 0.12), 0.002)
      }
    }
    const onLeave = () => {
      pointer = null
    }
    const onScroll = () => {
      if (frame && !motion.matches) scrollPush += (window.scrollY - scrollY) / window.innerHeight
      scrollY = window.scrollY
    }

    let resizeTimer = 0
    let width = window.innerWidth
    let height = window.innerHeight
    const onResize = () => {
      // Mobile address bars change the height while scrolling; ignore those.
      if (window.innerWidth === width && Math.abs(window.innerHeight - height) < 150) return
      clearTimeout(resizeTimer)
      resizeTimer = setTimeout(() => {
        width = window.innerWidth
        height = window.innerHeight
        if (!fluid) return
        reset()
        start()
      }, 200)
    }
    const onLost = (event) => {
      event.preventDefault()
      stop()
      fluid = null
      canvas.style.opacity = '0'
    }

    redrawRef.current = () => {
      if (fluid && !frame) fluid.render(darkRef.current)
    }

    setup()
    window.addEventListener('pointermove', onMove, { passive: true })
    window.addEventListener('pointerdown', onDown, { passive: true })
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', onResize)
    document.documentElement.addEventListener('pointerleave', onLeave)
    document.addEventListener('visibilitychange', start)
    motion.addEventListener('change', start)
    canvas.addEventListener('webglcontextlost', onLost)
    canvas.addEventListener('webglcontextrestored', setup)

    return () => {
      stop()
      clearTimeout(resizeTimer)
      redrawRef.current = null
      window.removeEventListener('pointermove', onMove)
      window.removeEventListener('pointerdown', onDown)
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('resize', onResize)
      document.documentElement.removeEventListener('pointerleave', onLeave)
      document.removeEventListener('visibilitychange', start)
      motion.removeEventListener('change', start)
      canvas.removeEventListener('webglcontextlost', onLost)
      canvas.removeEventListener('webglcontextrestored', setup)
    }
  }, [])

  return (
    <div aria-hidden="true" className="fluid-fallback fixed inset-0 -z-10 pointer-events-none overflow-hidden">
      <canvas ref={canvasRef} className="!w-full !h-full transition-opacity duration-700" style={{ opacity: 0 }} />
    </div>
  )
}
