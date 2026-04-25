import { vec } from "../../vec"

export type ImplicitFunction = (x: number, y: number) => number

export interface MarchOptions {
  f: ImplicitFunction
  xRange: vec.Vector2
  yRange: vec.Vector2
  step: vec.Vector2
  level?: number
  stitchPrecision?: number
  maxSegments?: number
  viewTransform?: vec.Matrix
  targetPx?: number
  maxRefineDepth?: number
}

type Point = vec.Vector2
type Segment = [Point, Point]

function keyOf([x, y]: Point, prec: number) {
  const kx = Math.round(x / prec)
  const ky = Math.round(y / prec)
  return `${kx}:${ky}`
}

function lerp(a: number, b: number, t: number) {
  return a + (b - a) * t
}

function interpolate(p0: Point, p1: Point, v0: number, v1: number, level: number): Point {
  const denom = v1 - v0
  if (!Number.isFinite(denom) || Math.abs(denom) < 1e-12) return p0
  const t = (level - v0) / denom
  return [lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t)]
}

export function contoursToPath(paths: Point[][]): string {
  let d = ""
  for (const poly of paths) {
    if (poly.length < 2) continue
    const [x0, y0] = poly[0]
    d += `M ${x0} ${y0} `
    for (let i = 1; i < poly.length; i++) {
      const [x, y] = poly[i]
      d += `L ${x} ${y} `
    }
  }
  return d.trim()
}

export function computeImplicitContours({
  f,
  xRange,
  yRange,
  step,
  level = 0,
  stitchPrecision,
  maxSegments = 200000,
}: MarchOptions): Point[][] {
  const [xMin, xMax] = xRange
  const [yMin, yMax] = yRange
  const [dx, dy] = step
  if (!(dx > 0) || !(dy > 0)) return []

  const prec = stitchPrecision ?? Math.min(dx, dy) * 1e-3
  const segments: Segment[] = []

  for (let y0 = yMin; y0 < yMax; y0 += dy) {
    const y1 = Math.min(y0 + dy, yMax)
    for (let x0 = xMin; x0 < xMax; x0 += dx) {
      const x1 = Math.min(x0 + dx, xMax)

      const pBL: Point = [x0, y0]
      const pBR: Point = [x1, y0]
      const pTR: Point = [x1, y1]
      const pTL: Point = [x0, y1]

      const vBL = f(pBL[0], pBL[1]) - level
      const vBR = f(pBR[0], pBR[1]) - level
      const vTR = f(pTR[0], pTR[1]) - level
      const vTL = f(pTL[0], pTL[1]) - level

      const hasNaN = [vBL, vBR, vTR, vTL].some((v) => !Number.isFinite(v))
      if (hasNaN) continue
      const pos = [vBL > 0, vBR > 0, vTR > 0, vTL > 0]
      const allPos = pos.every(Boolean)
      const allNeg = pos.every((b) => !b)
      if (allPos || allNeg) continue

      const crossings: { edge: number; pt: Point }[] = []
      if ((vBL > 0) !== (vBR > 0)) crossings.push({ edge: 0, pt: interpolate(pBL, pBR, vBL, vBR, level) })
      if ((vBR > 0) !== (vTR > 0)) crossings.push({ edge: 1, pt: interpolate(pBR, pTR, vBR, vTR, level) })
      if ((vTL > 0) !== (vTR > 0)) crossings.push({ edge: 2, pt: interpolate(pTL, pTR, vTL, vTR, level) })
      if ((vBL > 0) !== (vTL > 0)) crossings.push({ edge: 3, pt: interpolate(pBL, pTL, vBL, vTL, level) })

      if (crossings.length === 2) {
        segments.push([crossings[0].pt, crossings[1].pt])
      } else if (crossings.length === 4) {
        const cx = (x0 + x1) / 2
        const cy = (y0 + y1) / 2
        const vC = f(cx, cy) - level
        const pts = crossings.sort((a, b) => a.edge - b.edge).map((c) => c.pt)
        if (vC > 0) {
          segments.push([pts[0], pts[1]])
          segments.push([pts[2], pts[3]])
        } else {
          segments.push([pts[0], pts[3]])
          segments.push([pts[1], pts[2]])
        }
      }

      if (segments.length > maxSegments) break
    }
    if (segments.length > maxSegments) break
  }

  const startMap = new Map<string, number[]>()
  const endMap = new Map<string, number[]>()
  const ptsByKey = new Map<string, Point>()

  function addToMap(map: Map<string, number[]>, k: string, idx: number) {
    const arr = map.get(k)
    if (arr) arr.push(idx)
    else map.set(k, [idx])
  }

  for (let i = 0; i < segments.length; i++) {
    const [a, b] = segments[i]
    const ka = keyOf(a, prec)
    const kb = keyOf(b, prec)
    ptsByKey.set(ka, a)
    ptsByKey.set(kb, b)
    addToMap(startMap, ka, i)
    addToMap(endMap, kb, i)
  }

  const used = new Array<boolean>(segments.length).fill(false)
  const paths: Point[][] = []

  for (let i = 0; i < segments.length; i++) {
    if (used[i]) continue
    used[i] = true
    const [a0, b0] = segments[i]
    const ka0 = keyOf(a0, prec)
    const kb0 = keyOf(b0, prec)

    const poly: Point[] = [a0, b0]

    // forward from tail
    let tailKey = kb0
    while (true) {
      const candidates = startMap.get(tailKey) || []
      const nextIdx = candidates.find((idx) => !used[idx])
      if (nextIdx == null) break
      used[nextIdx] = true
      const [s0, s1] = segments[nextIdx]
      const k0 = keyOf(s0, prec)
      const k1 = keyOf(s1, prec)
      if (k0 === tailKey) {
        poly.push(s1)
        tailKey = k1
      } else if (k1 === tailKey) {
        poly.push(s0)
        tailKey = k0
      } else {
        break
      }
    }

    // backward from head
    let headKey = ka0
    while (true) {
      const candidates = endMap.get(headKey) || []
      const prevIdx = candidates.find((idx) => !used[idx])
      if (prevIdx == null) break
      used[prevIdx] = true
      const [s0, s1] = segments[prevIdx]
      const k0 = keyOf(s0, prec)
      const k1 = keyOf(s1, prec)
      if (k1 === headKey) {
        poly.unshift(s0)
        headKey = k0
      } else if (k0 === headKey) {
        poly.unshift(s1)
        headKey = k1
      } else {
        break
      }
    }

    paths.push(poly)
  }

  return paths
}

export function marchImplicitToPath(opts: MarchOptions): string {
  const paths = computeImplicitContours(opts)
  const { viewTransform, targetPx = 2.5, maxRefineDepth = 8, step, f, level = 0 } = opts
  if (!viewTransform) return contoursToPath(paths)

  const [dx, dy] = step
  const refinedPaths: Point[][] = []

  function toPx(p: Point): Point {
    return vec.transform(p, viewTransform as vec.Matrix)
  }

  function gradAt(p: Point, h: number): Point | null {
    const [x, y] = p
    const fx1 = f(x + h, y)
    const fx0 = f(x - h, y)
    const fy1 = f(x, y + h)
    const fy0 = f(x, y - h)
    if (!Number.isFinite(fx1) || !Number.isFinite(fx0) || !Number.isFinite(fy1) || !Number.isFinite(fy0)) return null
    return [(fx1 - fx0) / (2 * h), (fy1 - fy0) / (2 * h)]
  }

  function projectToLevel(p: Point, h: number, iters = 6): Point {
    let cur: Point = p
    for (let i = 0; i < iters; i++) {
      const g = gradAt(cur, h)
      if (!g) break
      const g2 = g[0] * g[0] + g[1] * g[1]
      if (!(g2 > 1e-20)) break
      const val = f(cur[0], cur[1]) - level
      const step = val / g2
      cur = [cur[0] - step * g[0], cur[1] - step * g[1]]
      if (Math.abs(val) < h * h) break
    }
    return cur
  }

  function refineSegment(a: Point, b: Point, depth: number, h: number): Point[] {
    if (depth >= maxRefineDepth) return [a, b]
    const ap = toPx(a)
    const bp = toPx(b)
    const len = Math.hypot(bp[0] - ap[0], bp[1] - ap[1])
    if (!(len > targetPx)) return [a, b]
    const mid: Point = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
    const pm = projectToLevel(mid, h)
    if (!Number.isFinite(pm[0]) || !Number.isFinite(pm[1])) return [a, b]
    const left = refineSegment(a, pm, depth + 1, h)
    const right = refineSegment(pm, b, depth + 1, h)
    return [...left.slice(0, -1), ...right]
  }

  const hFD = Math.min(dx, dy) * 0.5
  for (const poly of paths) {
    if (poly.length < 2) continue
    let refined: Point[] = [poly[0]]
    for (let i = 1; i < poly.length; i++) {
      const seg = refineSegment(poly[i - 1], poly[i], 0, hFD)
      refined.push(...seg.slice(1))
    }
    refinedPaths.push(refined)
  }

  return contoursToPath(refinedPaths)
}


export function createImplicitCoarseConstrain(paths: Point[][]) {
  function dist2(a: Point, b: Point) {
    const dx = a[0] - b[0]
    const dy = a[1] - b[1]
    return dx * dx + dy * dy
  }
  return function constrain(pt: Point): Point {
    if (!paths.length) return pt
    let best: { p: Point; d2: number } | null = null
    for (const poly of paths) {
      if (!poly || poly.length < 2) continue
      for (let i = 1; i < poly.length; i++) {
        const a = poly[i - 1]
        const b = poly[i]
        const abx = b[0] - a[0]
        const aby = b[1] - a[1]
        const apx = pt[0] - a[0]
        const apy = pt[1] - a[1]
        const ab2 = abx * abx + aby * aby
        const t = ab2 > 0 ? Math.max(0, Math.min(1, (apx * abx + apy * aby) / ab2)) : 0
        const cand: Point = [a[0] + t * abx, a[1] + t * aby]
        const d2 = dist2(cand, pt)
        if (!best || d2 < best.d2) best = { p: cand, d2 }
      }
    }
    return best ? best.p : pt
  }
}


