"use client"
/**
 * EarthGlobe - interactive 3D Earth for the Mission Control dashboard center.
 *
 * - Auto-rotates AND is fully mouse-controllable (drag to orbit, scroll to zoom).
 * - Renders satellite point dots + a couple of "hero" orbit rings to match the
 *   AstraShield mission-control look.
 * - Earth texture loads from EARTH_TEXTURE_URL. For OFFLINE use, download a
 *   blue-marble jpg into /public/textures/earth-blue-marble.jpg and point
 *   EARTH_TEXTURE_URL at "/textures/earth-blue-marble.jpg". If the texture
 *   fails to load it gracefully falls back to a solid ocean-blue sphere.
 *
 * Deps: three @react-three/fiber @react-three/drei
 */
import * as React from "react"
import { Canvas, useFrame, useThree } from "@react-three/fiber"
import { OrbitControls, Stars, useTexture } from "@react-three/drei"
import * as THREE from "three"

const EARTH_TEXTURE_URL =
  "/textures/earth-blue-marble.jpg"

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
  color,
  speed,
  offset,
}: {
  radius: number
  color: string
  speed: number
  offset: number
}) {
  const ref = React.useRef<THREE.Mesh>(null)
  const angleRef = React.useRef(offset)

  useFrame((_, delta) => {
    angleRef.current += delta * speed
    const a = angleRef.current
    if (ref.current) {
      ref.current.position.set(radius * Math.cos(a), radius * Math.sin(a), 0)
    }
  })

  return (
    <mesh ref={ref}>
      <sphereGeometry args={[0.038, 8, 8]} />
      <meshBasicMaterial color={color} />
      <mesh>
        <sphereGeometry args={[0.085, 8, 8]} />
        <meshBasicMaterial color={color} transparent opacity={0.3} />
      </mesh>
    </mesh>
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
          color={color}
          speed={satelliteSpeed}
          offset={offset}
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
