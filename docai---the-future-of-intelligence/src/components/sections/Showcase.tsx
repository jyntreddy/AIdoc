import { motion } from 'motion/react';

const showcaseItems = [
  {
    title: "Image Synthesis",
    image: "https://images.unsplash.com/photo-1620641788421-7a1c342ea42e?auto=format&fit=crop&q=80&w=800",
    size: "col-span-2 row-span-2",
  },
  {
    title: "Data Visualization",
    image: "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&q=80&w=800",
    size: "col-span-1 row-span-1",
  },
  {
    title: "Neural Mapping",
    image: "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&q=80&w=800",
    size: "col-span-1 row-span-2",
  },
  {
    title: "Predictive Analysis",
    image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&q=80&w=800",
    size: "col-span-1 row-span-1",
  },
];

export function Showcase() {
  return (
    <section id="showcase" className="py-32 px-4 bg-slate-950/50">
      <div className="container mx-auto">
        <div className="flex flex-col md:flex-row justify-between items-end mb-16 gap-8">
          <div className="space-y-4">
            <h2 className="text-4xl md:text-6xl font-bold">Immersive Showcase</h2>
            <p className="text-slate-400 max-w-xl font-light">
              Explore the boundaries of what's possible with our state-of-the-art 
              AI models and intuitive visualization tools.
            </p>
          </div>
          <button className="px-8 py-3 glass-panel rounded-full hover:bg-white/5 transition-colors">
            View All Projects
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 grid-rows-2 gap-4 h-[800px]">
          {showcaseItems.map((item, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, scale: 0.95 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.8, delay: i * 0.1 }}
              className={`${item.size} relative group rounded-3xl overflow-hidden glass-panel`}
            >
              <img 
                src={item.image} 
                alt={item.title}
                className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110 opacity-60 grayscale group-hover:grayscale-0"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-transparent to-transparent" />
              <div className="absolute bottom-8 left-8">
                <h3 className="text-2xl font-bold">{item.title}</h3>
                <p className="text-sky-400 font-mono text-sm uppercase tracking-widest mt-2">Module v4.2</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
