import * as React from "react"
import { Canvas, useFrame, useThree } from "@react-three/fiber"
import { OrbitControls, Stars, useTexture } from "@react-three/drei"
import * as THREE from "three"

const EARTH_TEXTURE_URL =
  "/textures/earth-blue-marble.jpg"

function useTransparentTexture(url: string, color: string) {
  const [texture, setTexture] = React.useState<THREE.Texture | null>(null)

  React.useEffect(() => {
    const img = new Image()
    img.crossOrigin = "anonymous"
    img.onload = () => {
      const canvas = document.createElement("canvas")
      // Size the canvas to leave space for a smooth outer glow
      const size = Math.max(img.width, img.height) * 1.6
      canvas.width = size
      canvas.height = size
      const ctx = canvas.getContext("2d")
      if (!ctx) return
      
      const cx = size / 2
      const cy = size / 2
      
      // Helper to convert hex colors to transparent RGBA
      const hexToRgba = (col: string, op: number) => {
        if (col.startsWith("#")) {
          const hex = col.slice(1)
          const r = parseInt(hex.substring(0, 2), 16)
          const g = parseInt(hex.substring(2, 4), 16)
          const b = parseInt(hex.substring(4, 6), 16)
          return `rgba(${r}, ${g}, ${b}, ${op})`
        }
        return col
      }

      // Draw a smooth, fading radial glow in the background matching the orbit ring's color
      const glowRadius = cx
      const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, glowRadius)
      grad.addColorStop(0, hexToRgba(color, 0.70))
      grad.addColorStop(0.25, hexToRgba(color, 0.35))
      grad.addColorStop(0.55, hexToRgba(color, 0.08))
      grad.addColorStop(1, "rgba(0, 0, 0, 0)")
      ctx.fillStyle = grad
      ctx.beginPath()
      ctx.arc(cx, cy, glowRadius, 0, Math.PI * 2)
      ctx.fill()
      
      // Draw satellite icon on top, keying out white background
      const tempCanvas = document.createElement("canvas")
      tempCanvas.width = img.width
      tempCanvas.height = img.height
      const tempCtx = tempCanvas.getContext("2d")
      if (tempCtx) {
        tempCtx.drawImage(img, 0, 0)
        const imgData = tempCtx.getImageData(0, 0, img.width, img.height)
        const data = imgData.data
        for (let i = 0; i < data.length; i += 4) {
          const r = data[i]
          const g = data[i + 1]
          const b = data[i + 2]
          if (r > 250 && g > 250 && b > 250) {
            data[i + 3] = 0 // transparent alpha
          }
        }
        tempCtx.putImageData(imgData, 0, 0)
        
        // Draw the transparent satellite icon centered on top of the radial glow
        ctx.drawImage(tempCanvas, cx - img.width / 2, cy - img.height / 2)
      }
      
      const tex = new THREE.CanvasTexture(canvas)
      tex.colorSpace = THREE.SRGBColorSpace
      setTexture(tex)
    }
    img.src = url
  }, [url, color])

  return texture
}

function Earth() {
  const ref = React.useRef<THREE.Mesh>(null)
  const map = useTexture(EARTH_TEXTURE_URL)

  useFrame((_, delta) => {
    if (ref.current) ref.current.rotation.y += delta * 0.05
  })

  return (
    <mesh ref={ref}>
      <sphereGeometry args={[2, 64, 64]} />
      <meshStandardMaterial
        map={map}
        emissive="#0a1a33"
        emissiveIntensity={0.25}
        metalness={0.05}
        roughness={0.9}
      />
    </mesh>
  )
}

function Atmosphere() {
  return (
    <mesh scale={1.06}>
      <sphereGeometry args={[2, 64, 64]} />
      <meshBasicMaterial
        color="#8283ff"
        transparent
        opacity={0.12}
        side={THREE.BackSide}
        blending={THREE.AdditiveBlending}
      />
    </mesh>
  )
}

function Satellites({ count = 320 }: { count?: number }) {
  const positions = React.useMemo(() => {
    const arr = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      const r = 2.25 + Math.random() * 0.9
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(2 * Math.random() - 1)
      arr[i * 3] = r * Math.sin(phi) * Math.cos(theta)
      arr[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
      arr[i * 3 + 2] = r * Math.cos(phi)
    }
    return arr
  }, [count])

  const ref = React.useRef<THREE.Points>(null)
  useFrame((_, delta) => {
    if (ref.current) ref.current.rotation.y += delta * 0.02
  })

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          args={[positions, 3]}
        />
      </bufferGeometry>
      <pointsMaterial size={0.035} color="#ff8c00" sizeAttenuation />
    </points>
  )
}

function RingSatellite({
  radius,
  speed,
  offset,
  texture,
}: {
  radius: number
  speed: number
  offset: number
  texture: THREE.Texture | null
}) {
  const ref = React.useRef<THREE.Sprite>(null)
  const angleRef = React.useRef(offset)

  useFrame((_, delta) => {
    angleRef.current += delta * speed
    const a = angleRef.current
    if (ref.current) {
      ref.current.position.set(radius * Math.cos(a), radius * Math.sin(a), 0)
    }
  })

  if (!texture) return null

  // Increased scale to 0.35 to accommodate the 1.6x glow margin on the canvas texture
  return (
    <sprite ref={ref} scale={[0.35, 0.35, 1]}>
      <spriteMaterial
        map={texture}
        transparent
        depthWrite={false}
      />
    </sprite>
  )
}

function OrbitRing({
  radius,
  color,
  tilt,
  satelliteCount = 2,
  satelliteSpeed = 0.22,
}: {
  radius: number
  color: string
  tilt: number
  satelliteCount?: number
  satelliteSpeed?: number
}) {
  const satelliteTexture = useTransparentTexture("/textures/satellite_icon.png", color)

  const points = React.useMemo(() => {
    const curve = new THREE.EllipseCurve(0, 0, radius, radius, 0, Math.PI * 2)
    return curve.getPoints(128).map((p) => new THREE.Vector3(p.x, p.y, 0))
  }, [radius])

  const geom = React.useMemo(
    () => new THREE.BufferGeometry().setFromPoints(points),
    [points]
  )

  const lineObj = React.useMemo(() => {
    const mat = new THREE.LineBasicMaterial({
      color: new THREE.Color(color),
      transparent: true,
      opacity: 0.55,
    })
    return new THREE.Line(geom, mat)
  }, [geom, color])

  const satelliteOffsets = React.useMemo(
    () =>
      Array.from({ length: satelliteCount }, (_, i) =>
        (i / satelliteCount) * Math.PI * 2
      ),
    [satelliteCount]
  )

  return (
    <group rotation={[tilt, tilt * 0.5, 0]}>
      <primitive object={lineObj} />
      {satelliteOffsets.map((offset, i) => (
        <RingSatellite
          key={i}
          radius={radius}
          speed={satelliteSpeed}
          offset={offset}
          texture={satelliteTexture}
        />
      ))}
    </group>
  )
}

export interface EarthGlobeProps {
  className?: string
}

export function EarthGlobe({ className }: EarthGlobeProps) {
  return (
    <div className={className} style={CONTAINER_STYLE}>
      <Canvas camera={CAMERA} dpr={[1, 2]}>
        <ambientLight intensity={0.7} />
        <directionalLight position={[5, 3, 5]} intensity={1.4} />
        <Stars radius={120} depth={60} count={4000} factor={4} fade speed={1} />
        <React.Suspense fallback={
          <mesh>
            <sphereGeometry args={[2, 64, 64]} />
            <meshStandardMaterial color="#16385f" emissive="#0a1a33" emissiveIntensity={0.25} metalness={0.05} roughness={0.9} />
          </mesh>
        }>
          <Earth />
        </React.Suspense>
        <Atmosphere />
        <Satellites />
        <OrbitRing radius={2.7} color="#ff3333" tilt={0.5} satelliteCount={2} satelliteSpeed={0.22} />
        <OrbitRing radius={3.1} color="#ccff00" tilt={-0.7} satelliteCount={3} satelliteSpeed={-0.18} />
        <OrbitRing radius={2.45} color="#8283ff" tilt={1.1} satelliteCount={1} satelliteSpeed={0.3} />
        <OrbitControls
          enablePan={false}
          enableZoom
          autoRotate
          autoRotateSpeed={0.35}
          minDistance={3.2}
          maxDistance={9}
          rotateSpeed={0.6}
        />
      </Canvas>
    </div>
  )
}

const CONTAINER_STYLE: React.CSSProperties = {
  width: "100%",
  height: "100%",
  cursor: "grab",
}

const CAMERA = { position: [0, 0, 6] as [number, number, number], fov: 45 }

export default EarthGlobe
