import { useState, useEffect } from 'react';
import { rolesAPI } from '../utils/api';
import {
    FiShield,
    FiCheck,
    FiInfo,
    FiSave,
    FiRefreshCw
} from 'react-icons/fi';
import toast from 'react-hot-toast';

const Roles = () => {
    const [roles, setRoles] = useState([]);
    const [selectedRoleId, setSelectedRoleId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(null);

    // Tüm sistem yetkileri
    const allPermissions = [
        { key: 'dashboard:view', label: 'Dashboard Görüntüleme', category: 'Genel', icon: FiInfo },
        { key: 'users:read', label: 'Kullanıcı Listeleme', category: 'Kullanıcı Yönetimi', icon: FiInfo },
        { key: 'users:manage', label: 'Kullanıcı Düzenleme', category: 'Kullanıcı Yönetimi', icon: FiInfo },
        { key: 'departments:manage', label: 'Departman Yönetimi', category: 'Sistem', icon: FiInfo },
        { key: 'roles:manage', label: 'Yetki Yönetimi', category: 'Sistem', icon: FiInfo },
        { key: 'conversations:manage', label: 'Konuşma Yönetimi', category: 'Operasyon', icon: FiInfo },
        { key: 'settings:manage', label: 'Sistem Ayarları', category: 'Sistem', icon: FiInfo },
    ];

    const groupedPermissions = allPermissions.reduce((acc, curr) => {
        if (!acc[curr.category]) acc[curr.category] = [];
        acc[curr.category].push(curr);
        return acc;
    }, {});

    useEffect(() => {
        loadRoles();
    }, []);

    const loadRoles = async () => {
        try {
            setLoading(true);
            const response = await rolesAPI.getAll();
            setRoles(response.data.roles);
            if (response.data.roles.length > 0) {
                setSelectedRoleId(response.data.roles[0]._id);
            }
        } catch (error) {
            console.error('Load roles error:', error);
        } finally {
            setLoading(false);
        }
    };

    const selectedRole = roles.find(r => r._id === selectedRoleId);

    const handleTogglePermission = (permissionKey) => {
        setRoles(roles.map(role => {
            if (role._id === selectedRoleId) {
                const newPermissions = role.permissions.includes(permissionKey)
                    ? role.permissions.filter(p => p !== permissionKey)
                    : [...role.permissions, permissionKey];
                return { ...role, permissions: newPermissions, isDirty: true };
            }
            return role;
        }));
    };

    const handleUpdateRole = async () => {
        if (!selectedRole) return;
        try {
            setSaving(selectedRole._id);
            await rolesAPI.update(selectedRole._id, {
                permissions: selectedRole.permissions,
                description: selectedRole.description
            });
            toast.success(`${selectedRole.name.toUpperCase()} yetkileri güncellendi`);
            setRoles(roles.map(r => r._id === selectedRole._id ? { ...r, isDirty: false } : r));
        } catch (error) {
            console.error('Update role error:', error);
        } finally {
            setSaving(null);
        }
    };

    const handleDescriptionChange = (description) => {
        setRoles(roles.map(role =>
            role._id === selectedRoleId ? { ...role, description, isDirty: true } : role
        ));
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
            </div>
        );
    }

    return (
        <div className="p-2 space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-secondary-900">Yetki Yönetimi</h1>
                <p className="text-secondary-600 mt-1 text-sm">Sistemdeki rollerin erişim yetkilerini yapılandırın</p>
            </div>

            <div className="flex flex-col lg:flex-row gap-4 items-start">
                {/* Left Sidebar: Role List */}
                <div className="w-full lg:w-64 flex-shrink-0">
                    <div className="bg-white rounded-sm border border-secondary-200 shadow-sm overflow-hidden">
                        <div className="px-4 py-3 bg-secondary-50 border-b border-secondary-200">
                            <h3 className="text-xs font-semibold text-secondary-900 uppercase tracking-wider">Roller</h3>
                        </div>
                        <div className="p-1 space-y-1">
                            {roles.map((role) => (
                                <button
                                    key={role._id}
                                    onClick={() => setSelectedRoleId(role._id)}
                                    className={`
                    w-full flex items-center justify-between px-3 py-3 rounded-sm transition-all duration-200
                    ${selectedRoleId === role._id
                                            ? 'bg-primary-50 text-primary-700 font-semibold border-l-4 border-primary-600'
                                            : 'text-secondary-700 hover:bg-secondary-50'
                                        }
                  `}
                                >
                                    <div className="flex items-center gap-3">
                                        <FiShield className={`w-4 h-4 ${selectedRoleId === role._id ? 'text-primary-600' : 'text-secondary-400'}`} />
                                        <span className="text-sm capitalize">{role.name}</span>
                                    </div>
                                    {role.isDirty && (
                                        <div className="w-1.5 h-1.5 rounded-full bg-primary-500" />
                                    )}
                                </button>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Right Content: Permission Details */}
                <div className="flex-1 w-full">
                    {selectedRole ? (
                        <div className="bg-white rounded-sm border border-secondary-200 shadow-sm animate-fadeIn">
                            {/* Card Header */}
                            <div className="px-6 py-4 border-b border-secondary-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                                <div className="flex-1">
                                    <div className="flex items-center gap-3">
                                        <h2 className="text-xl font-bold text-secondary-900 capitalize">
                                            {selectedRole.name} Yetkileri
                                        </h2>
                                        <span className="px-2 py-0.5 bg-secondary-100 text-secondary-600 text-[10px] font-medium rounded-full">
                                            ID: {selectedRole._id.slice(-6)}
                                        </span>
                                    </div>
                                    <input
                                        type="text"
                                        value={selectedRole.description}
                                        onChange={(e) => handleDescriptionChange(e.target.value)}
                                        placeholder="Bu rol için bir açıklama girin..."
                                        className="w-full mt-1 text-sm text-secondary-500 bg-transparent border-none focus:ring-0 p-0 hover:text-secondary-700"
                                    />
                                </div>

                                <div className="flex items-center gap-2">
                                    {selectedRole.isDirty && (
                                        <button
                                            onClick={handleUpdateRole}
                                            disabled={saving === selectedRole._id}
                                            className="btn btn-primary flex items-center gap-2 px-6 py-2 rounded-sm text-sm"
                                        >
                                            {saving === selectedRole._id ? (
                                                <FiRefreshCw className="w-4 h-4 animate-spin" />
                                            ) : (
                                                <FiSave className="w-4 h-4" />
                                            )}
                                            Değişiklikleri Kaydet
                                        </button>
                                    )}
                                </div>
                            </div>

                            {/* Permissions Content */}
                            <div className="p-6">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-6">
                                    {Object.entries(groupedPermissions).map(([category, perms]) => (
                                        <div key={category} className="space-y-3">
                                            <div className="flex items-center gap-2 pb-1 border-b border-secondary-100">
                                                <h3 className="text-xs font-bold text-secondary-400 uppercase tracking-widest">
                                                    {category}
                                                </h3>
                                            </div>
                                            <div className="space-y-2">
                                                {perms.map((perm) => (
                                                    <div
                                                        key={perm.key}
                                                        onClick={() => handleTogglePermission(perm.key)}
                                                        className={`
                              flex items-center justify-between p-3 rounded-sm border transition-all cursor-pointer group
                              ${selectedRole.permissions.includes(perm.key)
                                                                ? 'bg-primary-50 border-primary-200'
                                                                : 'bg-white border-secondary-200 hover:border-secondary-300'
                                                            }
                            `}
                                                    >
                                                        <div className="flex items-center gap-3">
                                                            <div className={`
                                p-2 rounded-sm transition-colors
                                ${selectedRole.permissions.includes(perm.key) ? 'bg-primary-100 text-primary-600' : 'bg-secondary-50 text-secondary-400'}
                              `}>
                                                                <perm.icon className="w-4 h-4" />
                                                            </div>
                                                            <div className="flex flex-col">
                                                                <span className={`text-sm ${selectedRole.permissions.includes(perm.key) ? 'font-semibold text-primary-900' : 'text-secondary-700'}`}>
                                                                    {perm.label}
                                                                </span>
                                                                <span className="text-[10px] text-secondary-400 font-mono tracking-tighter">{perm.key}</span>
                                                            </div>
                                                        </div>

                                                        <div className={`
                              w-5 h-5 rounded-sm flex items-center justify-center border transition-all
                              ${selectedRole.permissions.includes(perm.key)
                                                                ? 'bg-primary-600 border-primary-600 text-white'
                                                                : 'bg-white border-secondary-300'
                                                            }
                            `}>
                                                            {selectedRole.permissions.includes(perm.key) && <FiCheck className="w-3.5 h-3.5" />}
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>
                                    ))}
                                </div>

                                {selectedRole.name === 'admin' && (
                                    <div className="mt-8 p-4 bg-yellow-50 border border-yellow-100 rounded-sm flex items-start gap-3">
                                        <FiInfo className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
                                        <div className="space-y-1">
                                            <h4 className="text-sm font-bold text-yellow-900">Yönetici Erişimi Notu</h4>
                                            <p className="text-xs text-yellow-800 leading-relaxed">
                                                Yönetici rolü sistemin en üst düzey erişimine sahiptir. Yetkileri kısıtlarken dikkatli olun; bazı kritik yetkilerin kaldırılması panele erişiminizi engelleyebilir.
                                            </p>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    ) : (
                        <div className="bg-white rounded-sm border border-secondary-200 p-12 text-center shadow-sm">
                            <div className="w-16 h-16 bg-secondary-50 rounded-full flex items-center justify-center mx-auto mb-4">
                                <FiShield className="w-8 h-8 text-secondary-300" />
                            </div>
                            <h3 className="text-lg font-medium text-secondary-900">Rol Seçilmedi</h3>
                            <p className="text-secondary-500 mt-1">Yetkileri görüntülemek ve düzenlemek için sol menüden bir rol seçin.</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};


export default Roles;
