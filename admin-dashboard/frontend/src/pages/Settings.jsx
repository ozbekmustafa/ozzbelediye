import React, { useState, useEffect } from 'react';
import {
  FiSettings,
  FiSave,
  FiGlobe,
  FiPhone,
  FiUser,
  FiHome,
  FiRefreshCw
} from 'react-icons/fi';
import { settingsAPI } from '../utils/api';
import toast from 'react-hot-toast';

const Settings = () => {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [config, setConfig] = useState({
    belediye_adi: '',
    ai_ismi: '',
    web_sitesi: '',
    cagri_merkezi: '',
  });

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    try {
      setLoading(true);
      const response = await settingsAPI.get();
      if (response.data.success) {
        setConfig(response.data.data);
      }
    } catch (error) {
      console.error('Ayarlar yüklenirken hata:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    try {
      setSaving(true);
      const response = await settingsAPI.update(config);
      if (response.data.success) {
        toast.success('Sistem ayarları başarıyla güncellendi');
      }
    } catch (error) {
      console.error('Ayarlar kaydedilirken hata:', error);
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setConfig(prev => ({
      ...prev,
      [name]: value
    }));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <FiRefreshCw className="w-8 h-8 animate-spin text-primary-600" />
      </div>
    );
  }

  return (
    <div className="p-2 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900 flex items-center gap-2">
            <FiSettings className="text-primary-600" />
            Sistem Tanımları
          </h1>
          <p className="text-secondary-500 mt-1">Chatbot ve belediye genel bilgilerini düzenleyin.</p>
        </div>
      </div>

      <div className="max-w-4xl space-y-6">
        <form onSubmit={handleSave} className="space-y-6">
          {/* Belediye Bilgileri */}
          <div className="card">
            <div className="card-header bg-secondary-50">
              <h2 className="text-lg font-semibold text-secondary-800 flex items-center gap-2">
                <FiHome className="text-primary-600" />
                Belediye Kimliği
              </h2>
            </div>
            <div className="card-body space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="form-group">
                  <label className="form-label">Belediye Adı</label>
                  <input
                    type="text"
                    name="belediye_adi"
                    value={config.belediye_adi}
                    onChange={handleChange}
                    className="input"
                    placeholder="Örn: Ozz Belediyesi"
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Yapay Zeka Asistan Adı</label>
                  <input
                    type="text"
                    name="ai_ismi"
                    value={config.ai_ismi}
                    onChange={handleChange}
                    className="input"
                    placeholder="Örn: Ozz Asistan"
                    required
                  />
                </div>
              </div>
            </div>
          </div>

          {/* İletişim Bilgileri */}
          <div className="card">
            <div className="card-header bg-secondary-50">
              <h2 className="text-lg font-semibold text-secondary-800 flex items-center gap-2">
                <FiGlobe className="text-primary-600" />
                İletişim ve Erişilebilirlik
              </h2>
            </div>
            <div className="card-body space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="form-group">
                  <label className="form-label">Web Sitesi</label>
                  <input
                    type="text"
                    name="web_sitesi"
                    value={config.web_sitesi}
                    onChange={handleChange}
                    className="input"
                    placeholder="www.belediye.bel.tr"
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Çağrı Merkezi</label>
                  <input
                    type="text"
                    name="cagri_merkezi"
                    value={config.cagri_merkezi}
                    onChange={handleChange}
                    className="input"
                    placeholder="444 X XXX"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Kaydet Butonu */}
          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={saving}
              className="btn btn-primary px-8 py-3 shadow-md"
            >
              {saving ? (
                <>
                  <FiRefreshCw className="animate-spin" />
                  Kaydediliyor...
                </>
              ) : (
                <>
                  <FiSave />
                  Değişiklikleri Kaydet
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default Settings;
