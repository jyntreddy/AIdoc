import { motion, useScroll, useTransform } from 'motion/react';
import { useRef } from 'react';

const steps = [
  {
    title: "Project Initiation",
    description: "Definition of core objectives and neural architecture scaling parameters.",
    year: "Week 01"
  },
  {
    title: "Quantum Training",
    description: "Model immersion within our distributed GPU cluster for high-fidelity learning.",
    year: "Week 04"
  },
  {
    title: "Edge Optimization",
    description: "Pruning and quantization for sub-5ms inference across global edge nodes.",
    year: "Week 08"
  },
  {
    title: "DocAI Deployment",
    description: "Live integration with the DocAI ecosystem and real-time feedback loops.",
    year: "Week 12"
  }
];

export function Timeline() {
  const containerRef = useRef(null);
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start end", "end start"]
  });

  const height = useTransform(scrollYProgress, [0, 1], ["0%", "100%"]);

  return (
    <section ref={containerRef} className="py-32 px-4 relative overflow-hidden">
      <div className="container mx-auto max-w-4xl">
        <h2 className="text-4xl md:text-6xl font-bold text-center mb-32">The Evolution Path</h2>
        
        <div className="relative">
          {/* Vertical line */}
          <div className="absolute left-1/2 -translate-x-1/2 top-0 w-px h-full bg-slate-800">
            <motion.div 
              style={{ height }}
              className="w-full bg-gradient-to-b from-sky-400 to-purple-600 shadow-[0_0_10px_rgba(56,189,248,0.5)]" 
            />
          </div>

          <div className="space-y-32">
            {steps.map((step, i) => (
              <div key={i} className={`relative flex items-center ${i % 2 === 0 ? 'flex-row' : 'flex-row-reverse'}`}>
                <div className="w-1/2" />
                
                {/* Dot */}
                <div className="absolute left-1/2 -translate-x-1/2 w-4 h-4 rounded-full bg-slate-950 border-2 border-sky-400 z-10" />

                <motion.div 
                  initial={{ opacity: 0, x: i % 2 === 0 ? 50 : -50 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: "-100px" }}
                  transition={{ duration: 0.8 }}
                  className={`w-1/2 ${i % 2 === 0 ? 'pl-12' : 'pr-12 text-right'}`}
                >
                  <span className="text-sky-400 font-mono text-sm mb-2 block">{step.year}</span>
                  <h3 className="text-2xl font-bold mb-4">{step.title}</h3>
                  <p className="text-slate-400 leading-relaxed max-w-sm ml-auto mr-0">
                    {step.description}
                  </p>
                </motion.div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
