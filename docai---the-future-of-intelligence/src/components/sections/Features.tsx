import { motion } from 'motion/react';
import { Cpu, Globe, Layers, Shield, Zap, Search } from 'lucide-react';
import { cn } from '@/src/lib/utils';

const features = [
  {
    title: "Neural Engine",
    description: "Distributed GPU processing at the speed of thought.",
    icon: Cpu,
    color: "text-sky-400",
    bg: "from-sky-500/20 to-transparent"
  },
  {
    title: "Global Mesh",
    description: "Edge nodes delivering intelligence in under 5ms.",
    icon: Globe,
    color: "text-purple-400",
    bg: "from-purple-500/20 to-transparent"
  },
  {
    title: "Adaptive Layers",
    description: "Self-optimizing architecture that learns from your data.",
    icon: Layers,
    color: "text-indigo-400",
    bg: "from-indigo-500/20 to-transparent"
  },
  {
    title: "Quantum Security",
    description: "End-to-end encryption with post-quantum protocols.",
    icon: Shield,
    color: "text-emerald-400",
    bg: "from-emerald-500/20 to-transparent"
  },
  {
    title: "Sonic Speed",
    description: "Training cycles completed in seconds, not weeks.",
    icon: Zap,
    color: "text-amber-400",
    bg: "from-amber-500/20 to-transparent"
  },
  {
    title: "Semantic Search",
    description: "Context-aware retrieval for hyper-accurate insights.",
    icon: Search,
    color: "text-rose-400",
    bg: "from-rose-500/20 to-transparent"
  }
];

function FeatureCard({ feature, index }: { feature: any, index: number }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      className="group relative p-8 rounded-3xl glass-panel overflow-hidden"
    >
      <div className={cn("absolute inset-0 bg-gradient-to-br opacity-0 group-hover:opacity-100 transition-opacity duration-500", feature.bg)} />
      
      <div className="relative z-10 space-y-4">
        <div className={cn("w-12 h-12 rounded-2xl flex items-center justify-center glass-panel group-hover:scale-110 transition-transform duration-500", feature.color)}>
          <feature.icon className="w-6 h-6" />
        </div>
        
        <div className="space-y-2">
          <h3 className="text-xl font-semibold">{feature.title}</h3>
          <p className="text-slate-400 leading-relaxed">
            {feature.description}
          </p>
        </div>
      </div>
      
      {/* Decorative arrow */}
      <div className="absolute bottom-6 right-6 opacity-0 group-hover:opacity-100 transition-all duration-300 translate-x-4 group-hover:translate-x-0">
        <Zap className="w-5 h-5 text-sky-400" />
      </div>
    </motion.div>
  );
}

export function Features() {
  return (
    <section id="features" className="py-32 px-4 relative">
      <div className="container mx-auto">
        <div className="flex flex-col items-center text-center space-y-4 mb-20">
          <h2 className="text-4xl md:text-6xl font-bold">Cutting-Edge Capabilities</h2>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, i) => (
            <FeatureCard key={feature.title} feature={feature} index={i} />
          ))}
        </div>
      </div>
    </section>
  );
}
