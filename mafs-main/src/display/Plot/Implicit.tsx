import * as React from "react"
import { usePaneContext } from "../../context/PaneContext"
import { useTransformContext } from "../../context/TransformContext"
import { Theme, Stroked } from "../Theme"
import { vec } from "../../vec"
import { marchImplicitToPath, computeImplicitContours, createImplicitCoarseConstrain, type ImplicitFunction } from "./ImplicitUtils"

export interface ImplicitProps extends Stroked {
  /** f(x,y) - level = 0 的零等值线 */
  f: ImplicitFunction
  /** 等值线水平，默认 0 */
  level?: number
  /** 可选裁剪域（默认使用 PaneContext 当前可视域） */
  domain?: { x?: vec.Vector2; y?: vec.Vector2 }
  /** 像素步长（越小越精细，默认 8） */
  gridPxStep?: number
  /** 可选 path 属性 */
  svgPathProps?: React.SVGProps<SVGPathElement>
  /** 暴露粗定位约束函数：用于将可动点限制在该隐式曲线的折线近似上 */
  onConstrainReady?: (constrain: (p: vec.Vector2) => vec.Vector2) => void
}

export function Implicit({
  f,
  level = 0,
  domain,
  color = Theme.foreground,
  weight = 2,
  opacity = 1.0,
  style = "solid",
  gridPxStep = 8,
  svgPathProps = {},
  onConstrainReady,
}: ImplicitProps) {
  const { viewTransform } = useTransformContext()
  const { xPaneRange, yPaneRange } = usePaneContext()

  const xRange = (domain?.x ?? xPaneRange) as vec.Vector2
  const yRange = (domain?.y ?? yPaneRange) as vec.Vector2

  // 从像素步长反推世界步长：使 |[dx,0]|px ≈ gridPxStep
  const [dx, dy] = React.useMemo(() => {
    const pxPerUnitX = vec.mag(vec.transform([1, 0], viewTransform))
    const pxPerUnitY = vec.mag(vec.transform([0, 1], viewTransform))
    const safe = (v: number) => (v > 1e-9 ? v : 1e-9)
    const dx = gridPxStep / safe(pxPerUnitX)
    const dy = gridPxStep / safe(pxPerUnitY)
    return [dx, dy] as vec.Vector2
  }, [viewTransform, gridPxStep])

  const d = React.useMemo(() => {
    return marchImplicitToPath({
      f,
      xRange,
      yRange,
      step: [dx, dy],
      level,
      viewTransform,
      targetPx: 2.0,
      maxRefineDepth: 8,
    })
  }, [f, xRange[0], xRange[1], yRange[0], yRange[1], dx, dy, level])

  // 生成粗定位约束并回调
  React.useEffect(() => {
    if (!onConstrainReady) return
    const paths = computeImplicitContours({ f, xRange, yRange, step: [dx, dy], level })
    const safePaths = Array.isArray(paths) ? paths.filter((p) => Array.isArray(p) && p.length >= 2) : []
    const constrain = createImplicitCoarseConstrain(safePaths)
    onConstrainReady(constrain)
  }, [onConstrainReady, f, xRange[0], xRange[1], yRange[0], yRange[1], dx, dy, level])

  return (
    <path
      d={d}
      strokeWidth={weight}
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
      {...svgPathProps}
      style={{
        stroke: color || "var(--mafs-fg)",
        strokeOpacity: opacity,
        strokeDasharray: style === "dashed" ? "var(--mafs-line-stroke-dash-style)" : undefined,
        vectorEffect: "non-scaling-stroke",
        transform: "var(--mafs-view-transform)",
        ...(svgPathProps.style || {}),
      }}
    />
  )
}

Implicit.displayName = "Plot.Implicit"


