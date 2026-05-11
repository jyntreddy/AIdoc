import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { PerspectiveCamera, Environment, Float, Sphere, MeshDistortMaterial, Points, PointMaterial } from '@react-three/drei';
import { Suspense, useRef, useMemo } from 'react';
import * as THREE from 'three';

function ParticleField({ count = 2000 }) {
  const points = useMemo(() => {
    const p = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      p[i * 3] = (Math.random() - 0.5) * 15;
      p[i * 3 + 1] = (Math.random() - 0.5) * 15;
      p[i * 3 + 2] = (Math.random() - 0.5) * 15;
    }
    return p;
  }, [count]);

  const pointsRef = useRef<THREE.Points>(null);

  useFrame((state) => {
    if (!pointsRef.current) return;
    pointsRef.current.rotation.x = state.clock.getElapsedTime() * 0.05;
    pointsRef.current.rotation.y = state.clock.getElapsedTime() * 0.03;
  });

  return (
    <Points ref={pointsRef} positions={points} stride={3} frustumCulled={false}>
      <PointMaterial
        transparent
        color="#38bdf8"
        size={0.02}
        sizeAttenuation={true}
        depthWrite={false}
        blending={THREE.AdditiveBlending}
      />
    </Points>
  );
}

function NeuralOrb() {
  const meshRef = useRef<THREE.Mesh>(null);
  const glowRef = useRef<THREE.Mesh>(null);
  const coreRef = useRef<THREE.Mesh>(null);
  const { mouse } = useThree();

  useFrame((state) => {
    if (!meshRef.current || !glowRef.current || !coreRef.current) return;
    
    const time = state.clock.getElapsedTime();
    
    // Smooth mouse follow with parallax layers
    const targetX = mouse.x * 3.5;
    const targetY = mouse.y * 3.5;
    
    // Main Body
    meshRef.current.position.x = THREE.MathUtils.lerp(meshRef.current.position.x, targetX, 0.05);
    meshRef.current.position.y = THREE.MathUtils.lerp(meshRef.current.position.y, targetY, 0.05);
    meshRef.current.rotation.z = time * 0.2;
    meshRef.current.rotation.y = time * 0.1;
    
    // Aura Glow (lag behind for organic feel)
    glowRef.current.position.x = THREE.MathUtils.lerp(glowRef.current.position.x, targetX * 1.15, 0.03);
    glowRef.current.position.y = THREE.MathUtils.lerp(glowRef.current.position.y, targetY * 1.15, 0.03);
    glowRef.current.rotation.z = -time * 0.15;
    
    // Core (tighter movement)
    coreRef.current.position.x = THREE.MathUtils.lerp(coreRef.current.position.x, targetX, 0.08);
    coreRef.current.position.y = THREE.MathUtils.lerp(coreRef.current.position.y, targetY, 0.08);
    
    // Dynamic distortion based on mouse movement speed
    const distTarget = 0.4 + Math.abs(mouse.x + mouse.y) * 0.2;
    if (meshRef.current.material instanceof THREE.MeshStandardMaterial) {
       // Note: MeshDistortMaterial exports properties to the mesh material
    }
  });

  return (
    <group>
      <Float speed={4} rotationIntensity={2} floatIntensity={2}>
        {/* Main Plasma Body */}
        <Sphere args={[2, 128, 128]} ref={meshRef}>
          <MeshDistortMaterial
            color="#8b5cf6"
            speed={4}
            distort={0.5}
            radius={1}
            metalness={1}
            roughness={0}
            emissive="#d946ef"
            emissiveIntensity={2.5}
          />
        </Sphere>
        
        {/* Inner Glowing Core */}
        <Sphere args={[1.2, 64, 64]} ref={coreRef}>
          <MeshDistortMaterial
            color="#ec4899"
            speed={6}
            distort={0.4}
            radius={1}
            emissive="#ffffff"
            emissiveIntensity={3}
          />
        </Sphere>

        {/* Outer Aura/Rim */}
        <Sphere args={[2.4, 128, 128]} ref={glowRef}>
          <MeshDistortMaterial
            color="#3b82f6"
            speed={2}
            distort={0.6}
            radius={1}
            transparent
            opacity={0.3}
            side={THREE.BackSide}
            emissive="#60a5fa"
            emissiveIntensity={4}
          />
        </Sphere>
      </Float>

      {/* Static Wireframe Shell for Technical Detail */}
      <Sphere args={[3.5, 64, 64]}>
        <meshStandardMaterial
          color="#38bdf8"
          wireframe
          transparent
          opacity={0.05}
          metalness={1}
          roughness={0}
        />
      </Sphere>
    </group>
  );
}

export function Scene() {
  return (
    <div className="fixed inset-0 -z-10 bg-[#020617]">
      <Canvas shadows dpr={[1, 2]}>
        <PerspectiveCamera makeDefault position={[0, 0, 8]} fov={50} />
        <ambientLight intensity={0.2} />
        
        {/* Moving Rim Lights */}
        <pointLight position={[10, 10, 10]} intensity={2} color="#38bdf8" />
        <pointLight position={[-10, -10, -10]} intensity={2} color="#8b5cf6" />
        <pointLight position={[0, 0, 5]} intensity={1} color="#ffffff" />
        
        <Suspense fallback={null}>
          <NeuralOrb />
          <ParticleField />
          <Environment preset="night" />
        </Suspense>

        {/* Global fog for depth */}
        <fog attach="fog" args={['#020617', 5, 20]} />
      </Canvas>
    </div>
  );
}
