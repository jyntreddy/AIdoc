import { Dashboard } from './components/sections/Dashboard';
import { Scene } from './components/canvas/Scene';
import { SmoothScroll } from './components/layout/SmoothScroll';
import { motion, useScroll, useSpring } from 'motion/react';
import { Rocket, Bell, Search, User, Settings } from 'lucide-react';
import { useEffect, useState } from 'react';

function CustomCursor() {
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [isPointer, setIsPointer] = useState(false);

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setPosition({ x: e.clientX, y: e.clientY });
      const target = e.target as HTMLElement;
      setIsPointer(window.getComputedStyle(target).cursor === 'pointer');
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  return (
    <motion.div
      className="custom-cursor hidden md:block"
      animate={{
        x: position.x - 10,
        y: position.y - 10,
        scale: isPointer ? 2.5 : 1,
      }}
      transition={{ type: 'spring', damping: 25, stiffness: 250, mass: 0.5 }}
    />
  );
}

function Navbar() {
  return (
    <nav className="fixed top-0 w-full z-50 py-4 glass-panel border-b border-white/5">
      <div className="container mx-auto px-6 flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <div className="w-10 h-10 bg-sky-500 rounded-xl flex items-center justify-center neon-glow">
              <Rocket className="w-6 h-6 text-slate-950" />
            </div>
            <span className="text-2xl font-bold tracking-tighter">DOCAI</span>
          </div>
          
          <div className="hidden lg:flex items-center space-x-1 p-1 bg-white/5 rounded-xl border border-white/5">
            <button className="px-4 py-2 text-sm font-medium bg-white/10 rounded-lg">Performance</button>
            <button className="px-4 py-2 text-sm font-medium text-slate-400 hover:text-white transition-colors">Analytics</button>
            <button className="px-4 py-2 text-sm font-medium text-slate-400 hover:text-white transition-colors">Security</button>
          </div>
        </div>

        <div className="flex items-center space-x-6">
          <div className="hidden md:flex items-center space-x-4">
             <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                <input className="bg-slate-950/50 border border-white/10 rounded-lg pl-10 pr-4 py-2 text-xs focus:outline-none focus:border-sky-500/50 w-64" placeholder="Search neural logs..." />
             </div>
             <button className="p-2 hover:bg-white/5 rounded-lg transition-colors relative">
                <Bell className="w-5 h-5 text-slate-400" />
                <span className="absolute top-2 right-2 w-2 h-2 bg-sky-500 rounded-full border border-slate-950" />
             </button>
             <button className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                <Settings className="w-5 h-5 text-slate-400" />
             </button>
          </div>
          <div className="w-10 h-10 rounded-full bg-slate-800 border border-white/10 flex items-center justify-center overflow-hidden cursor-pointer">
             <User className="w-6 h-6 text-slate-500" />
          </div>
        </div>
      </div>
    </nav>
  );
}

function Footer() {
  return (
    <footer className="py-10 px-4 border-t border-white/5 mt-auto">
      <div className="container mx-auto flex flex-col md:flex-row justify-between items-center text-sm text-slate-500">
          <div className="flex items-center space-x-2 text-white mb-4 md:mb-0">
            <Rocket className="w-6 h-6 text-sky-400" />
            <span className="text-xl font-bold">DOCAI</span>
          </div>
          <div className="flex space-x-8">
            <a href="#" className="hover:text-white transition-colors">Status</a>
            <a href="#" className="hover:text-white transition-colors">API Keys</a>
            <a href="#" className="hover:text-white transition-colors">Documentation</a>
            <p className="hidden md:block">© 2026 DocAI Core Unit</p>
          </div>
      </div>
    </footer>
  );
}

export default function App() {
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, {
    stiffness: 100,
    damping: 30,
    restDelta: 0.001
  });

  return (
    <SmoothScroll>
      <div className="relative min-h-screen flex flex-col bg-[#020617] text-white">
        <motion.div 
          className="fixed top-0 left-0 right-0 h-1 bg-sky-500 origin-left z-[100]" 
          style={{ scaleX }}
        />
        <div className="noise-overlay" />
        <CustomCursor />
        <Scene />
        <Navbar />
        
        <main className="flex-1 pt-24 pb-12">
          <Dashboard />
        </main>

        <Footer />
      </div>
    </SmoothScroll>
  );
}
