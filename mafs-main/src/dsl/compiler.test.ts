import { describe, it, expect } from "vitest"
import { compileAiFragment } from "./compiler"

describe("compileAiFragment", () => {
  it("wraps simple Coordinates and Plots into Mafs", () => {
    const src = `
<Coordinates.Cartesian />
<Plot.OfX y={Math.sin} color={Theme.blue} />
<Plot.OfY x={(x: number) => 2 / (1 + Math.exp(-x)) - 1} color={Theme.pink} />
`
    const { code } = compileAiFragment(src, { componentName: "Demo" })
    // Import presence without enforcing order
    expect(code).toContain("import {")
    expect(code).toContain(" from \"mafs\"")
    expect(code).toContain("Mafs")
    expect(code).toContain("Coordinates")
    expect(code).toContain("Plot")
    expect(code).toContain("Theme")
    // 兼容有/无默认 pan zoom 两种编译结果
    expect(code.includes("<Mafs>") || code.includes("<Mafs pan zoom>")).toBe(true)
    expect(code).toContain("<Coordinates.Cartesian />")
    expect(code).toContain("<Plot.OfX y={Math.sin} color={Theme.blue} />")
  })

  it("expands useMovablePoint macro and $-refs", () => {
    const src = `
<Coordinates.Cartesian />
<useMovablePoint id="p1" initial={[0,0]} color={Theme.blue} constrain="vertical" />
<Circle center="$p1" radius={0.5} />
<Text x="$p1.x" y="$p1.y">P1</Text>
`
    const { code } = compileAiFragment(src, { componentName: "Demo" })
    // Verify macro expansion without relying on exact spacing
    expect(code).toContain("const p1 = useMovablePoint(")
    expect(code).toContain("color: Theme.blue")
    expect(code).toContain("constrain: \"vertical\"")
    expect(code).toContain("<Circle center={p1.point} radius={0.5} />")
    expect(code).toContain("<Text x={p1.x} y={p1.y}")
    expect(code).toContain("{p1.element}")
  })

  it("converts safe function strings to arrow functions", () => {
    const src = `
<Plot.OfX y="sin(x)" />
`
    const { code } = compileAiFragment(src)
    expect(code).toContain("y={((x) => Math.sin(x))}")
  })

  it("extracts id-bound objects and rewrites props", () => {
    const src = `
<Circle id="O" center={[0,0]} radius={3} />
`
    const { code } = compileAiFragment(src)
    expect(code).toContain("const O = { center: [0,0], radius: 3 }")
    expect(code).toContain("<Circle center={O.center} radius={O.radius} />")
  })

  it("converts <plot id y=\"...\"/> to Plot.OfX and registers expr/fn", () => {
    const src = `
<plot id="F" y="sin(x) + x^2" color={Theme.blue} domain={[-4,4]} />
`
    const { code } = compileAiFragment(src)
    expect(code).toContain("const F_expr = \"sin(x) + x^2\"")
    // allow either pow form or inline x*x depending on normalizer
    expect(code).toMatch(/const F_fn = \(x\) => .*sin\(x\).*\+/)
    expect(code).toContain("const F = { expr: F_expr, fn: F_fn }")
    expect(code).toContain("<Plot.OfX y={F_fn} color={Theme.blue} domain={[-4,4]} />")
  })

  it("converts <Line.Tangent plot at/> into PointSlope with derivative", () => {
    const src = `
<plot id="F" y="x^2" />
<Line.Tangent plot={F} at={[1]} />
`
    const { code } = compileAiFragment(src)
    expect(code).toContain("import { derivative } from \"mathjs\"")
    expect(code).toContain("const tng1_m = derivative(F_expr, \"x\").evaluate({ x: 1 })")
    expect(code).toContain("<Line.PointSlope point={[1, F_fn(1)]} slope={tng1_m}")
  })

  it("supports dist(A,B) in props and <let>", () => {
    const src = `
<useMovablePoint id="A" initial={[0,0]} />
<useMovablePoint id="B" initial={[3,4]} />
<let name={r} value={dist(A,B)} />
<Circle center="$A" radius={r} />
`
    const { code } = compileAiFragment(src)
    expect(code).toContain("function __pt(")
    expect(code.replace(/\s+/g, " ")).toContain("const r = vec.dist(__pt(A), __pt(B))")
    expect(code).toContain("<Circle center={A.point} radius={r} />")
  })
})


