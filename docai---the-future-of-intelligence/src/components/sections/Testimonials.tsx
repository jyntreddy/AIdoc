import { motion } from 'motion/react';
import { Quote } from 'lucide-react';

const testimonials = [
  {
    name: "Alex Rivera",
    role: "CTO @ TechFlow",
    content: "Nexus AI has completely transformed how we deploy neural models. The speed and security are unparalleled in the industry.",
    avatar: "https://i.pravatar.cc/150?u=alex"
  },
  {
    name: "Sarah Chen",
    role: "Lead Researcher @ DeepMind",
    content: "The visualization tools provided by Nexus are a game changer for our data science teams. It's intuitive and powerful.",
    avatar: "https://i.pravatar.cc/150?u=sarah"
  },
  {
    name: "James Wilson",
    role: "Founder @ Synth Intelligence",
    content: "We've scaled our API requests by 10x without any latency issues. The global mesh network is truly something else.",
    avatar: "https://i.pravatar.cc/150?u=james"
  }
];

export function Testimonials() {
  return (
    <section className="py-32 px-4 relative">
      <div className="container mx-auto">
        <h2 className="text-4xl md:text-6xl font-bold text-center mb-20 text-gradient">Trusted by the Best</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {testimonials.map((t, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: i * 0.1 }}
              className="p-10 rounded-[2.5rem] glass-panel relative group"
            >
              <Quote className="absolute top-8 right-8 w-12 h-12 text-sky-500/20 group-hover:text-sky-500/40 transition-colors" />
              <div className="space-y-6 relative z-10">
                <p className="text-xl text-slate-300 italic font-light leading-relaxed">
                  "{t.content}"
                </p>
                
                <div className="flex items-center space-x-4">
                  <img src={t.avatar} alt={t.name} className="w-12 h-12 rounded-full border border-sky-500/50" />
                  <div>
                    <h4 className="font-bold text-white">{t.name}</h4>
                    <p className="text-sm text-slate-500">{t.role}</p>
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
