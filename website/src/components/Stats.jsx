import React from 'react';
import { motion } from 'framer-motion';
import { Clock, TrendingUp, Users, Activity } from 'lucide-react';

const stats = [
    {
        icon: <Users className="w-6 h-6" />,
        value: "60-70%",
        label: "Personel Yükü Azalması",
        desc: "Rutin her 10 talepten 7'si yapay zeka tarafından çözülür.",
        color: "from-sky-500 to-indigo-500"
    },
    {
        icon: <Clock className="w-6 h-6" />,
        value: "7/24",
        label: "Kesintisiz Hizmet",
        desc: "Personel mesaisi biter, Belediye Asistanı asla uyumaz.",
        color: "from-indigo-500 to-purple-500"
    },
    {
        icon: <TrendingUp className="w-6 h-6" />,
        value: "6 sn",
        label: "Maksimum Yanıt Süresi",
        desc: "Vatandaş beklemez, belediye hızıyla fark yaratır.",
        color: "from-emerald-500 to-teal-500"
    }
];

const Stats = () => {
    return (
        <section className="py-24 relative overflow-hidden">
            <div className="container mx-auto px-6">
                <div className="grid md:grid-cols-3 gap-8">
                    {stats.map((item, i) => (
                        <motion.div
                            key={i}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            transition={{ delay: i * 0.1 }}
                            className="glass-morphism p-10 rounded-[2.5rem] border-white/5 relative group cursor-default"
                        >
                            <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${item.color} opacity-[0.03] blur-3xl group-hover:opacity-10 transition-opacity`} />

                            <div className="flex items-center gap-4 mb-8">
                                <div className="w-12 h-12 rounded-xl bg-white/5 flex items-center justify-center text-sky-400 border border-white/10">
                                    {item.icon}
                                </div>
                                <span className="text-xs font-bold uppercase tracking-[0.2em] text-slate-500">Performans</span>
                            </div>

                            <h3 className="text-6xl font-black mb-4 tracking-tighter text-white">
                                {item.value}
                            </h3>

                            <h4 className="text-xl font-bold text-sky-400 mb-4">{item.label}</h4>
                            <p className="text-slate-400 leading-relaxed text-sm">
                                {item.desc}
                            </p>
                        </motion.div>
                    ))}
                </div>
            </div>
        </section>
    );
};

export default Stats;
