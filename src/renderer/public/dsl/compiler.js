/*
  Minimal AI-friendly DSL compiler for Mafs fragments
  - Input: JSX-like fragment containing meaningful Mafs components and pseudo-macros
  - Output, macro expansion

  Supported features (MVP):
  - <Mafs.Config ... /> pseudo component to configure Mafs wrapper props
  - <useMovablePoint id="p1" initial={[0,0]} color={Theme.blue} constrain="vertical" /> macro
    -> emits: const p1 = useMovablePoint([...], { color, constrain }) and injects {p1.element}
  - $-references in string-valued attributes:
    - "$p1" -> {p1.point}
    - "$p1.x" -> {p1.x}
    - "$p1.y" -> {p1.y}
  - Function string shortcuts (safe subset): e.g. y="sin(x)" -> y={(x)=>Math.sin(x)}

  Security considerations:
  - No eval/new Function. We only transform a small, safe expression subset.
  - Attribute expression passthrough is string-based and not executed by compiler.
*/





const VECTOR_ATTRS = new Set([
  "center",
  "point",
  "point1",
  "point2",
  "tip",
  "tail",
  "at",
])

const SCALAR_ATTRS = new Set(["x", "y", "radius", "angle", "weight", "opacity"]) // not exhaustive

// Full import list from src/index.tsx (values only)
const ALL_MAFS_IMPORTS = [
  "Mafs",
  "Coordinates",
  "labelPi",
  "Plot",
  "Line",
  "Circle",
  "Ellipse",
  "Polygon",
  "Polyline",
  "Point",
  "Vector",
  "Image",
  "Text",
  "Theme",
  "MovablePoint",
  "MovablePointDisplay",
  "useMovable",
  "useMovablePoint",
  "useStopwatch",
  "vec",
  "Transform",
  "useTransformContext",
  "usePaneContext",
  "Debug",
  "LaTeX",
]

const MATH_IDENTIFIERS = [
  "sin",
  "cos",
  "tan",
  "asin",
  "acos",
  "atan",
  "exp",
  "log",
  "sqrt",
  "pow",
  "abs",
  "floor",
  "ceil",
  "min",
  "max",
]

const CONST_IDENTIFIERS = ["PI", "E"]

function sanitizeId(id): string {
  const cleaned = id.replace(/[^A-Za-z0-9_]/g, "_")
  return /^[A-Za-z_]/.test(cleaned) ? cleaned : `_${cleaned}`
}

function stripComments(input): string {
  return input.replace(/\/\*[\s\S]*?\*\//g, "").replace(/([^)\/\/.*$/gm, "$1")
}

function extractAndRemoveMafsConfig(fragment) {
  const configRegex = /<\s*Mafs\.Config\s*([^>]*)\/>/g
  let mafsPropsRaw = ""
  const matches= []
  let m: RegExpExecArray | null
  while ((m = configRegex.exec(fragment))) {
    matches.push(m[0])
    if (m[1]) {
      mafsPropsRaw += (mafsPropsRaw ? " " : "") + m[1].trim()
    }
  }
  let cleaned = fragment
  for (const full of matches) cleaned = cleaned.replace(full, "")
  return { cleaned, mafsPropsRaw }
}



function parseAttributes(attrRaw), string> {
  const attrs= {}
  // very small attribute parser supporting key="..." and key={...}
  const re = /([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\{[\s\S]*?\}|"[\s\S]*?"|'[\s\S]*?')/g
  let m: RegExpExecArray | null
  while ((m = re.exec(attrRaw))) {
    const key = m[1]
    let val = m[2].trim()
    if (val.startsWith("\"") || val.startsWith("'")) {
      val = val.slice(1, -1) // strip quotes
    } else if (val.startsWith("{") && val.endsWith("}")) {
      val = val.slice(1, -1)
    }
    attrs[key] = val.trim()
  }
  return attrs
}

function extractAndRemoveMovablePointMacros(fragment): { cleaned: string; macros: MovablePointMacro[]; warnings: string[] } {
  const macroRegex = /<\s*useMovablePoint\s*([^>]*)\/>/g
  const macros= []
  const warnings= []
  const matches= []
  let m: RegExpExecArray | null
  while ((m = macroRegex.exec(fragment))) {
    matches.push(m[0])
    const attrs = parseAttributes(m[1] || "")
    if (!attrs.id) {
      warnings.push("useMovablePoint: missing required id")
      continue
    }
    const id = sanitizeId(attrs.id)
    const macro= { id }
    if (attrs.initial) macro.initial = attrs.initial
    if (attrs.color) macro.color = attrs.color
    if (attrs.constrain) macro.constrain = attrs.constrain
    macros.push(macro)
  }
  let cleaned = fragment
  for (const full of matches) cleaned = cleaned.replace(full, "")
  return { cleaned, macros, warnings }
}

function transformDollarRefsInAttributes(fragment): string {
  // Replace attribute value patterns like center="$p1" -> center={p1.point}
  // and x="$p1.x" -> x={p1.x}
  return fragment.replace(/([A-Za-z_][A-Za-z0-9_\.]*)\s*=\s*"\$([A-Za-z_][A-Za-z0-9_]*)(\.(x|y))?"/g, (_m, attr, id, _dot, axis) => {
    const varName = sanitizeId(id)
    if (axis === "x" || axis === "y") {
      return `${attr}={${varName}.${axis}}`
    }
    // vector-like
    if (VECTOR_ATTRS.has(attr)) return `${attr}={${varName}.point}`
    if (SCALAR_ATTRS.has(attr)) return `${attr}={${varName}}`
    // default to .point
    return `${attr}={${varName}.point}`
  })
}

function transformFunctionStrings(fragment): { transformed: string; warnings: string[] } {
  const warnings= []
  // Matches attributes like y="sin(x)" or x="2/(1+exp(-y))-1"
  const attrFnRe = /([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]+)"/g
  const transformed = fragment.replace(attrFnRe, (m, attrName, expr) => {
    // treat as function if contains variable x or y and only safe tokens
    const hasX = /\bx\b/.test(expr)
    const hasY = /\by\b/.test(expr)
    const hasVar = hasX || hasY
    if (!hasVar) return m

    const unsafe = /\b(new|this|constructor|prototype|globalThis|window|document|import|class|await|function|=>)\b/.test(expr)
    if (unsafe) {
      warnings.push(`Skipped unsafe expression in attribute ${attrName}`)
      return m
    }

    // Qualify math names
    let body = expr
    for (const id of MATH_IDENTIFIERS) {
      const re = new RegExp(`(^|[^.A-Za-z0-9_])${id}\\s*\\(`, "g")
      body = body.replace(re, (_mm, p1) => `${p1}Math.${id}(`)
    }
    for (const c of CONST_IDENTIFIERS) {
      const re = new RegExp(`(^|[^.A-Za-z0-9_])${c}(?![A-Za-z0-9_])`, "g")
      body = body.replace(re, (_mm, p1) => `${p1}Math.${c}`)
    }
    // aliases and power operator
    body = body.replace(/(^|[^.A-Za-z0-9_])(pi|Pi|π)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.PI`)
    body = body.replace(/(^|[^.A-Za-z0-9_])(e)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.E`)
    body = rewritePowOperators(body)

    // parameters: for Implicit f support two params when both present
    if (attrName === "f") {
      const params = hasX && hasY ? "x, y" : hasX ? "x" : "y"
      return `${attrName}={((${params}) => ${body})}`
    }
    const param = hasX ? "x" : "y"
    return `${attrName}={((${param}) => ${body})}`
  })
  return { transformed, warnings }
}

function extractAndRewriteIdBindings(fragment): {
  cleaned: string
  preamble: string
} {
   end: number; text: string }
  const replacements= []
  const constLines= []

  function handleMatches(pattern, input): string {
    pattern.lastIndex = 0
    let m: RegExpExecArray | null
    const localReplacements= []
    while ((m = pattern.exec(input))) {
      const full = m[0]
      const tag = m[1]
      const attrsRaw = m[2] || ""
      const attrs = parseAttributes(attrsRaw)
      if (!attrs.id) continue
      const id = sanitizeId(attrs.id)

      // Build const object excluding id
      const entries = Object.entries(attrs).filter(([k]) => k !== "id")
      if (entries.length === 0) continue
      const obj = entries.map(([k, v]) => `${k}: ${v}`).join(", ")
      constLines.push(`  const ${id} = { ${obj} };`)

      // Rebuild tag with props pointing to the object fields
      const newProps = entries.map(([k]) => `${k}={${id}.${k}}`).join(" ")
      const isSelfClosing = full.endsWith("/>")
      const open = isSelfClosing ? `<${tag}${newProps ? " " + newProps : ""} />` : `<${tag}${newProps ? " " + newProps : ""}>`
      localReplacements.push({ start: m.index, end: m.index + full.length, text: open })
    }

    if (localReplacements.length === 0) return input
    // Apply local replacements sequentially
    let result = ""
    let cursor = 0
    for (const r of localReplacements) {
      result += input.slice(cursor, r.start) + r.text
      cursor = r.end
    }
    result += input.slice(cursor)
    return result
  }

  // Pass 1: self-closing tags
  fragment = handleMatches(/<\s*([A-Za-z][A-Za-z0-9\.\-]*)\s*([^>]*)\/>/g, fragment)
  // Pass 2: opening tags (with children)
  fragment = handleMatches(/<\s*([A-Za-z][A-Za-z0-9\.\-]*)\s*([^>]*)>/g, fragment)

  const preamble = constLines.join("\n") + (constLines.length ? "\n" : "")
  return { cleaned, preamble }
}

function convertInfixToJsArrow(param, expr): string {
  // Qualify math names and constants
  let body = expr
  for (const id of MATH_IDENTIFIERS) {
    const re = new RegExp(`(^|[^.A-Za-z0-9_])${id}\\s*\\(`, "g")
    body = body.replace(re, (_mm, p1) => `${p1}Math.${id}(`)
  }
  for (const c of CONST_IDENTIFIERS) {
    const re = new RegExp(`(^|[^.A-Za-z0-9_])${c}(?![A-Za-z0-9_])`, "g")
    body = body.replace(re, (_mm, p1) => `${p1}Math.${c}`)
  }
  // Constant aliases: pi/π -> Math.PI, e -> Math.E (standalone only)
  body = body.replace(/(^|[^.A-Za-z0-9_])(pi|Pi|π)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.PI`)
  body = body.replace(/(^|[^.A-Za-z0-9_])(e)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.E`)
  // Replace caret power operator with Math.pow
  body = rewritePowOperators(body)
  return `(${param}) => ${body}`
}

function convertInfixToJsArrow2(expr): string {
  let body = expr
  for (const id of MATH_IDENTIFIERS) {
    const re = new RegExp(`(^|[^.A-Za-z0-9_])${id}\\s*\\(`, "g")
    body = body.replace(re, (_mm, p1) => `${p1}Math.${id}(`)
  }
  for (const c of CONST_IDENTIFIERS) {
    const re = new RegExp(`(^|[^.A-Za-z0-9_])${c}(?![A-Za-z0-9_])`, "g")
    body = body.replace(re, (_mm, p1) => `${p1}Math.${c}`)
  }
  body = body.replace(/(^|[^.A-Za-z0-9_])(pi|Pi|π)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.PI`)
  body = body.replace(/(^|[^.A-Za-z0-9_])(e)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.E`)
  body = rewritePowOperators(body)
  return `(x, y) => ${body}`
}

function extractImplicitPlot(fragment): {
  cleaned: string
  preamble: string
  warnings: string[]
  implicitIds: Set<string>
  registry: ImplicitRegistry
} {
  const re = /<\s*Plot\.Implicit\s*([^>]*)\/>/g
  const replacements: { start: number; end: number; text: string }[] = []
  const pre= []
  const warnings= []
  const implicitIds = new Set<string>()
  const registry= new Map()

  let m: RegExpExecArray | null
  while ((m = re.exec(fragment))) {
    const full = m[0]
    const attrsRaw = m[1] || ""
    const attrs = parseAttributes(attrsRaw)
    const id = attrs.id ? sanitizeId(attrs.id) = attrs.f
    if (!id || !f) {
      warnings.push("<Plot.Implicit/> requires id and f=\"expr\"")
      continue
    }

    const exprConst = `${id}_expr`
    const fnConst = `${id}_fn`
    const arrow = convertInfixToJsArrow2(f)
    pre.push(`  const ${exprConst} = ${JSON.stringify(f)};`)
    pre.push(`  const ${fnConst} = ${arrow};`)
    pre.push(`  const ${id} = { expr: ${exprConst}, fn: ${fnConst} };`)
    pre.push(`  const ${id}_isImplicit = true;`)
    // holder for runtime constrain
    pre.push(`  let ${id}_constrain = (p) => p;`)
    implicitIds.add(id)
    registry.set(id, { exprConst, fnConst })

    const restEntries = Object.entries(attrs).filter(([k]) => k !== "id" && k !== "f")
    const newProps = [`f={${fnConst}}`, `onConstrainReady={(c) => (${id}_constrain = c)}`, ...restEntries.map(([k, v]) => `${k}={${v}}`)].join(" ")
    const replacement = `<Plot.Implicit ${newProps} />`
    replacements.push({ start: m.index, end: m.index + full.length, text: replacement })
  }

  if (replacements.length === 0) return { cleaned, preamble: "", warnings, implicitIds, registry }
  let out = ""
  let cursor = 0
  for (const r of replacements) {
    out += fragment.slice(cursor, r.start) + r.text
    cursor = r.end
  }
  out += fragment.slice(cursor)
  return { cleaned, preamble: pre.join("\n") + (pre.length ? "\n" : ""), warnings, implicitIds, registry }
}

function rewritePowOperators(src): string {
  // Replace left^right with Math.pow(left,right) iteratively until no caret remains.
  // Supports identifiers, dot-access, simple calls like sin(x), and parenthesized groups.
  let s = src
  const token = "(?:[A-Za-z0-9_\\.]+(?:\\([^()]*\\))?|\\([^()]*\\))"
  const powRe = new RegExp(`(${token})\\s*\\^\\s*(${token})`)
  // Iterate until all ^ are replaced
  let guard = 0
  while (powRe.test(s)) {
    s = s.replace(powRe, "Math.pow($1, $2)")
    if (++guard > 1000) break
  }
  return s
}

// Globally rewrite bare math calls used in arbitrary JS braces (e.g., sqrt(...) -> Math.sqrt(...))
function rewriteMathCallsEverywhere(fragment): string {
  return fragment.replace(/(^|[^.A-Za-z0-9_])sqrt\s*\(/g, (_m, p1) => `${p1}Math.sqrt(`)
}

 fnConst: string }>
 fnConst: string }>

function extractPlotOfX(fragment): {
  cleaned: string
  preamble: string
  registry: PlotRegistry
  warnings: string[]
} {
  const re = /<\s*plot(?!\.)\b\s*([^>]*)\/>/gi
  const replacements: { start: number; end: number; text: string }[] = []
  const pre= []
  const registry= new Map()
  const warnings= []

  let m: RegExpExecArray | null
  while ((m = re.exec(fragment))) {
    const full = m[0]
    const attrsRaw = m[1] || ""
    const attrs = parseAttributes(attrsRaw)
    const id = attrs.id ? sanitizeId(attrs.id) = attrs.y
    if (!id || !y) {
      warnings.push("<plot/> requires id and y=\"expr\"")
      continue
    }

    // Register expr and fn names
    const exprConst = `${id}_expr`
    const fnConst = `${id}_fn`
    registry.set(id, { exprConst, fnConst })

    // Build fn from infix
    const arrow = convertInfixToJsArrow("x", y)

    // Emit preamble consts and id object
    pre.push(`  const ${exprConst} = ${JSON.stringify(y)};`)
    pre.push(`  const ${fnConst} = ${arrow};`)
    pre.push(`  const ${id} = { expr: ${exprConst}, fn: ${fnConst} };`)

    // Rebuild props for Plot.OfX (drop id and original y)
    const restEntries = Object.entries(attrs).filter(([k]) => k !== "id" && k !== "y")
    const newProps = [`y={${fnConst}}`, ...restEntries.map(([k, v]) => `${k}={${v}}`)].join(" ")
    const replacement = `<Plot.OfX ${newProps} />`
    replacements.push({ start: m.index, end: m.index + full.length, text: replacement })
  }

  if (replacements.length === 0) return { cleaned, preamble: "", registry, warnings }
  let out = ""
  let cursor = 0
  for (const r of replacements) {
    out += fragment.slice(cursor, r.start) + r.text
    cursor = r.end
  }
  out += fragment.slice(cursor)
  return { cleaned, preamble: pre.join("\n") + (pre.length ? "\n" : ""), registry, warnings }
}

function extractLetDeclarations(
  fragment,
  transformExpr: (s) => string,
): { cleaned: string; preamble: string; warnings: string[] } {
  const re = /<\s*let\s*([^>]*)\/>/g
  const warnings= []
  const pre= []
  const removals: { start: number; end: number }[] = []
  let m: RegExpExecArray | null
  while ((m = re.exec(fragment))) {
    const attrs = parseAttributes(m[1] || "")
    const name = attrs.name ? sanitizeId(attrs.name) = attrs.value
    if (!name || !value) {
      warnings.push("<let/> requires name and value")
      continue
    }
    // Only allow number-like expressions, including dist(...)
    // We rely on upstream safety (no eval) and only transform 'dist' if present
    const rhs = transformExpr(value)
    pre.push(`  const ${name} = ${rhs};`)
    removals.push({ start: m.index, end: m.index + m[0].length })
  }
  if (removals.length === 0) return { cleaned, preamble: "", warnings }
  let out = ""
  let cursor = 0
  for (const r of removals) {
    out += fragment.slice(cursor, r.start)
    cursor = r.end
  }
  out += fragment.slice(cursor)
  return { cleaned, preamble: pre.join("\n") + (pre.length ? "\n" : ""), warnings }
}

function extractLineTangent(
  fragment,
  plots,
  implicit): { cleaned: string; preamble: string; needsMathDerivative: boolean; warnings: string[] } {
  const re = /<\s*(?:Line\.Tangent|line\.tangent)\s*([^>]*)\/>/g
  const replacements: { start: number; end: number; text: string }[] = []
  const pre= []
  const warnings= []
  let needsMath = false

  let m= 0
  while ((m = re.exec(fragment))) {
    const full = m[0]
    const attrsRaw = m[1] || ""
    const attrs = parseAttributes(attrsRaw)
    const plotRef = attrs.plot
    const at = attrs.at
    if (!plotRef || !at) {
      warnings.push("<Line.Tangent/> requires plot and at props")
      continue
    }
    const plotId = sanitizeId(plotRef)
    const reg = plots.get(plotId)
    const imp = implicit.get(plotId)
    // If explicit OfX plot exists, keep current behavior; otherwise, try implicit tangent using implicitId_fn
    // Parse at array,y]
    let xExpr: string
    let yExpr= at.match(/^\s*\[\s*([^,\]]+)\s*(?:,\s*([^\]]+)\s*)?\]$/)
    if (atMatch) {
      xExpr = atMatch[1]
      yExpr = atMatch[2] ? atMatch[2] : (reg ? `${reg.fnConst}(${xExpr})` : `${xExpr}`)
    } else {
      // Support id refs={$p1} or at={p1} or at={p1.point}
      const idOnly = at.match(/^\s*\$?([A-Za-z_][A-Za-z0-9_]*)\s*$/)
      const idPoint = at.match(/^\s*\$?([A-Za-z_][A-Za-z0-9_]*)\.point\s*$/)
      if (idOnly) {
        const idr = sanitizeId(idOnly[1])
        xExpr = `${idr}.x`
        yExpr = `${idr}.y`
      } else if (idPoint) {
        const idr = sanitizeId(idPoint[1])
        xExpr = `${idr}.point[0]`
        yExpr = `${idr}.point[1]`
      } else {
        warnings.push("at must be [x] or [x,y] or an id like $p1 / p1 / p1.point")
        continue
      }
    }
    const id = `tng${++counter}`
    const mName = `${id}_m`
    if (reg) {
      pre.push(`  const ${mName} = derivative(${reg.exprConst}, "x").evaluate({ x: ${xExpr} });`)
      needsMath = true
      const restEntries = Object.entries(attrs).filter(([k]) => k !== "plot" && k !== "at")
      const restProps = restEntries.map(([k, v]) => `${k}={${v}}`).join(" ")
      const repl = `<Line.PointSlope point={[${xExpr}, ${yExpr}]} slope={${mName}}${restProps ? " " + restProps : ""} />`
      replacements.push({ start: m.index, end: m.index + full.length, text: repl })
    } else {
      if (!imp) { warnings.push(`Unknown plot id: ${plotId}`); continue }
      // Implicit tangent (symbolic)= -Fx/Fy at (x,y)
      pre.push(`  const ${mName}_Fx = derivative(${imp.exprConst}, "x");`)
      pre.push(`  const ${mName}_Fy = derivative(${imp.exprConst}, "y");`)
      pre.push(
        `  const ${mName} = (function(){ const _x = ${xExpr}; const _y = ${yExpr}; const Fx = ${mName}_Fx.evaluate({ x: _x, y: _y }); const Fy = ${mName}_Fy.evaluate({ x: _x, y: _y }); return (Math.abs(Fy) < 1e-12 ? (Fx>0? Infinity : -Infinity) : (-Fx / Fy)); })();`,
      )
      needsMath = true
      const restEntries = Object.entries(attrs).filter(([k]) => k !== "plot" && k !== "at")
      const restProps = restEntries.map(([k, v]) => `${k}={${v}}`).join(" ")
      const repl = `<Line.PointSlope point={[${xExpr}, ${yExpr}]} slope={${mName}}${restProps ? " " + restProps : ""} />`
      replacements.push({ start: m.index, end: m.index + full.length, text: repl })
    }
  }

  if (replacements.length === 0) return { cleaned, preamble: "", needsMathDerivative, warnings }
  let out = ""
  let cursor = 0
  for (const r of replacements) {
    out += fragment.slice(cursor, r.start) + r.text
    cursor = r.end
  }
  out += fragment.slice(cursor)
  return { cleaned, preamble: pre.join("\n") + (pre.length ? "\n" : ""), needsMathDerivative, warnings }
}

function inferImports(_fragment, _macros): Set<string> {
  // Force import all Mafs exports to simplify optional syntax handling
  return new Set<string>(ALL_MAFS_IMPORTS)
}

function buildMacroPreamble(macros, plots?): string {
  if (macros.length === 0) return ""
  let out = ""
  for (const m of macros) {
    const args= []
    const options= []
    args.push(m.initial ? m.initial : "[0, 0]")
    if (m.color) options.push(`color: ${m.color}`)
    if (m.constrain) {
      const isSimple = /^(horizontal|vertical)$/.test(m.constrain)
      if (isSimple) {
        options.push(`constrain: ${JSON.stringify(m.constrain)}`)
      } else {
        const fnId = sanitizeId(m.constrain)
        const plotFn = plots?.get(fnId)?.fnConst
        // 隐式曲线：优先桥接 id_constrain；显式函数：保持原有垂直投影，不引用未声明变量。
        if (plotFn) {
          options.push(`constrain: (pt) => [pt[0], ${plotFn}(pt[0])]`)
        } else {
          options.push(
            `constrain: (pt) => (typeof ${fnId}_constrain === 'function' ? ${fnId}_constrain(pt) )`,
          )
        }
      }
    }
    const optStr = options.length ? `, { ${options.join(", ")} }` : ""
    out += `  const ${m.id} = useMovablePoint(${args.join(", ")} ${optStr});\n`
  }
  return out
}

function injectMacroElements(fragment, macros): string {
  if (macros.length === 0) return fragment
  let injected = fragment
  for (const m of macros) {
    // Inject {id.element} at the end of tree (naive). Users typically declare shapes that can use $id earlier.
    injected += `\n{${m.id}.element}`
  }
  return injected
}

function compileAiFragment(input, options?): CompileResult {
  const warnings= []
  const componentName = options?.componentName || "Example"

  // 1) strip comments to ease parsing
  let fragment = stripComments(input).trim()

  // 2) extract Mafs.Config
  const cfg = extractAndRemoveMafsConfig(fragment)
  fragment = cfg.cleaned
  let mafsPropsRaw = cfg.mafsPropsRaw.trim()
  if (!mafsPropsRaw) {
    mafsPropsRaw = "pan zoom"
  }

  // 3) extract macros
  const macroRes = extractAndRemoveMovablePointMacros(fragment)
  fragment = macroRes.cleaned
  warnings.push(...macroRes.warnings)

  // 3.5) extract plot (OfX) before function transform
  const plotRes = extractPlotOfX(fragment)
  fragment = plotRes.cleaned
  warnings.push(...plotRes.warnings)

  // 3.55) extract Plot.Implicit (two-arg implicit curves) before function transform
  const implicitRes = extractImplicitPlot(fragment)
  fragment = implicitRes.cleaned
  warnings.push(...implicitRes.warnings)

  // 3.6) extract Line.Tangent using plot registry
  const tanRes = extractLineTangent(fragment, plotRes.registry, implicitRes.registry)
  fragment = tanRes.cleaned
  warnings.push(...tanRes.warnings)

  // 3.7) warn if useMovablePoint constrain refers to unknown plot/implicit id (for developer feedback)
  for (const m of macroRes.macros) {
    if (!m.constrain) continue
    const isSimple = /^(horizontal|vertical)$/.test(m.constrain)
    if (isSimple) continue
    const id = sanitizeId(m.constrain)
    const hasExplicit = plotRes.registry.has(id)
    const hasImplicit = implicitRes.registry.has(id)
    if (!hasExplicit && !hasImplicit) warnings.push(`constrain refers to unknown plot id: ${id}`)
  }

  // 4) transform $-references in attributes
  fragment = transformDollarRefsInAttributes(fragment)

  // 5) function strings -> arrow functions
  const fnTrans = transformFunctionStrings(fragment)
  fragment = fnTrans.transformed
  warnings.push(...fnTrans.warnings)

  // 5.2) helper to transform dist(a,b) in expression strings
  let needsPtHelper = false
  function injectDist(expr): string {
    const before = expr
    const replaced = expr.replace(/dist\(\s*([^,]+?)\s*,\s*([^\)]+?)\s*\)/g, (_m, a, b) => {
      needsPtHelper = true
      return `vec.dist(__pt(${a}), __pt(${b}))`
    })
    return replaced
  }

  // 5.3) <let name value />
  const letRes = extractLetDeclarations(fragment, injectDist)
  fragment = letRes.cleaned
  warnings.push(...letRes.warnings)

  // 5.5) id-bound prop objects -> preamble const and prop rewrites
  const idRes = extractAndRewriteIdBindings(fragment)
  fragment = idRes.cleaned

  // 5.6) Apply dist(...) injection for remaining props/expressions and global math call rewrites
  fragment = injectDist(fragment)
  fragment = rewriteMathCallsEverywhere(fragment)

  // 6) infer imports
  const imports = inferImports(fragment, macroRes.macros)

  // 7) build code
  const importList = Array.from(imports).sort().join(", ")
  let preamble = ""
  preamble += buildMacroPreamble(macroRes.macros, plotRes.registry)
  preamble += plotRes.preamble
  preamble += implicitRes.preamble
  preamble += tanRes.preamble
  if (needsPtHelper) {
    preamble +=
      "  function __pt(p) {\n" +
      "    if (Array.isArray(p)) return p;\n" +
      "    if (p && Array.isArray(p.point)) return p.point;\n" +
      "    if (p && typeof p.x === 'number' && typeof p.y === 'number') return [p.x, p.y];\n" +
      "    if (p && Array.isArray(p.center)) return p.center;\n" +
      "    return p;\n" +
      "  }\n"
  }
  preamble += letRes.preamble
  preamble += idRes.preamble
  const withMacroElements = injectMacroElements(fragment, macroRes.macros)

  const code = [
    `import * as React from "react"`,
    `import { ${importList} } from "mafs"`,
    tanRes.needsMathDerivative ? `import { derivative } from "mathjs"` : "",
    ``,
    `default function ${componentName}() {`,
    preamble ? preamble : "",
    `  return (`,
    `    <Mafs${mafsPropsRaw ? " " + mafsPropsRaw : ""}>`,
    `      ${withMacroElements.replace(/\n/g, "\n      ")}`,
    `    </Mafs>`,
    `  )`,
    `}`,
    ``,
  ]
    .filter(Boolean)
    .join("\n")

  return { code, warnings }
}



