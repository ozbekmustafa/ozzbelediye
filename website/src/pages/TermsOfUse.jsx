import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { ArrowLeft, FileText, Gavel, AlertCircle, CheckCircle } from 'lucide-react';
import { Link } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';

const TermsOfUse = () => {
    useEffect(() => {
        window.scrollTo(0, 0);
    }, []);

    return (
        <div className="min-h-screen bg-[#020617] text-slate-200 selection:bg-sky-500/30">
            <Header />

            <main className="pt-32 pb-20">
                <div className="container mx-auto px-6 max-w-4xl">
                    <Link to="/" className="inline-flex items-center gap-2 text-sky-400 hover:text-sky-300 transition-colors mb-12 group">
                        <ArrowLeft size={20} className="group-hover:-translate-x-1 transition-transform" />
                        Ana Sayfaya Dön
                    </Link>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="glass-morphism rounded-[2.5rem] p-8 md:p-16 border-white/5 relative overflow-hidden"
                    >
                        <div className="absolute top-0 left-0 w-64 h-64 bg-indigo-500/5 rounded-full blur-[100px]" />

                        <div className="flex items-center gap-4 mb-8">
                            <div className="w-12 h-12 rounded-xl bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20 text-indigo-400">
                                <Gavel size={24} />
                            </div>
                            <h1 className="text-4xl md:text-5xl font-bold tracking-tight">Kullanım Şartları</h1>
                        </div>

                        <div className="space-y-12 text-slate-400 leading-relaxed text-lg">
                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4">1. Hizmet Kapsamı</h2>
                                <p>
                                    BelediyeAsistanı, belediyelerin vatandaş iletişimi süreçlerini yapay zeka ile modernize eden bir ekosistemdir. Sistemin kullanımı, bu şartların kabul edildiği anlamına gelir. Biz, teknolojiyi sağlarız; ancak her talebin nihai karar vericisi yetkili belediye personelidir.
                                </p>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-3">
                                    <AlertCircle size={24} className="text-orange-400" />
                                    2. Sorumluluk Sınırları
                                </h2>
                                <p>
                                    Yapay zeka modellerimiz yüksek doğruluk oranına sahip olsa da, sistemimiz her zaman bir "danışman" ve "asistan" olarak konumlanmalıdır. Teknik aksaklıklardan veya AI tarafından üretilen verilerin yanlış yorumlanmasından kaynaklanan doğrudan veya dolaylı zararlardan BelediyeAsistanı sorumlu tutulamaz.
                                </p>
                            </section>

                            <section className="bg-white/5 rounded-3xl p-8 border border-white/10">
                                <h2 className="text-xl font-bold text-white mb-4 italic">Kritik Uyarı</h2>
                                <p className="text-sm">
                                    Acil durum (yangın, hayati tehlike vb.) bildirimleri için lütfen yapay zeka asistanı yerine doğrudan resmi acil hatları (112) kullanınız. BelediyeAsistanı bir acil müdahale sistemi değildir.
                                </p>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-3">
                                    <FileText size={24} className="text-sky-400" />
                                    3. Fikri Mülkiyet
                                </h2>
                                <p>
                                    BelediyeAsistanı markası, kullanılan tüm algoritmalar, yazılım kodları ve tasarım ögeleri projenin fikri mülkiyetidir. İzinsiz kopyalanması, tersine mühendislik uygulanması veya benzer platformlarda kullanılması yasal takibat sebebidir.
                                </p>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-3">
                                    <CheckCircle size={24} className="text-emerald-400" />
                                    4. Hizmet Değişikliği
                                </h2>
                                <p>
                                    Teknolojinin gelişimi ve yasal düzenlemeler gereği BelediyeAsistanı, bu şartları dilediği zaman güncelleme hakkını saklı tutar. Güncel şartlar bu platform üzerinden sürekli olarak erişilebilir olacaktır.
                                </p>
                            </section>
                        </div>
                    </motion.div>
                </div>
            </main>

            <Footer />
        </div>
    );
};

export default TermsOfUse;
