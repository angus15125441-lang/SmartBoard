/**
 * Gallery Main Logic
 * 图库主逻辑 - 懒加载、设置管理
 */

(function() {
    'use strict';

    // 全局状态
    const state = {
        images: [],
        filteredImages: [],
        config: {
            grid_columns: 4,
            hover_effects: true,
            animations: true,
            lazy_load: true
        }
    };

    // 初始化
    function init() {
        // 从全局数据加载
        if (window.GALLERY_DATA) {
            state.images = window.GALLERY_DATA.images || [];
            state.config = { ...state.config, ...window.GALLERY_DATA.config };
        }

        state.filteredImages = [...state.images];

        // 初始化懒加载
        initLazyLoad();

        // 初始化设置面板
        initSettings();

        // 应用初始配置
        applyConfig();

        console.log(`✅ Gallery initialized with ${state.images.length} images`);
    }

    // 懒加载图片
    function initLazyLoad() {
        if (!state.config.lazy_load) {
            // 如果不使用懒加载，直接加载所有图片
            loadAllImages();
            return;
        }

        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    loadImage(img);
                    observer.unobserve(img);
                }
            });
        }, {
            rootMargin: '50px'
        });

        // 观察所有懒加载图片
        document.querySelectorAll('.gallery-image.lazy').forEach(img => {
            imageObserver.observe(img);
        });
    }

    // 加载单张图片
    function loadImage(img) {
        const src = img.dataset.src;
        if (src) {
            img.src = src;
            img.classList.remove('lazy');
            img.classList.add('loaded');

            img.onerror = function() {
                console.error(`Failed to load image: ${src}`);
                img.alt = '图片加载失败';
            };
        }
    }

    // 加载所有图片
    function loadAllImages() {
        document.querySelectorAll('.gallery-image.lazy').forEach(img => {
            loadImage(img);
        });
    }

    // 初始化设置面板
    function initSettings() {
        const settingsBtn = document.getElementById('settings-btn');
        const settingsPanel = document.getElementById('settings-panel');
        const closeSettingsBtn = document.getElementById('close-settings');

        // 打开设置面板
        if (settingsBtn) {
            settingsBtn.addEventListener('click', () => {
                settingsPanel.classList.add('active');
            });
        }

        // 关闭设置面板
        if (closeSettingsBtn) {
            closeSettingsBtn.addEventListener('click', () => {
                settingsPanel.classList.remove('active');
            });
        }

        // 网格列数调整
        const gridColumnsInput = document.getElementById('grid-columns');
        const gridColumnsValue = document.getElementById('grid-columns-value');

        if (gridColumnsInput) {
            gridColumnsInput.addEventListener('input', (e) => {
                const value = parseInt(e.target.value);
                gridColumnsValue.textContent = value;
                state.config.grid_columns = value;
                updateGridColumns(value);
            });
        }

        // 悬停效果开关
        const hoverEffectsInput = document.getElementById('hover-effects');
        if (hoverEffectsInput) {
            hoverEffectsInput.addEventListener('change', (e) => {
                state.config.hover_effects = e.target.checked;
                toggleHoverEffects(e.target.checked);
            });
        }

        // 动画效果开关
        const animationsInput = document.getElementById('animations');
        if (animationsInput) {
            animationsInput.addEventListener('change', (e) => {
                state.config.animations = e.target.checked;
                toggleAnimations(e.target.checked);
            });
        }

        // 显示文件名开关
        const showFilenameInput = document.getElementById('show-filename');
        if (showFilenameInput) {
            showFilenameInput.addEventListener('change', (e) => {
                toggleFilenames(e.target.checked);
            });
        }
    }

    // 应用配置
    function applyConfig() {
        updateGridColumns(state.config.grid_columns);
        toggleHoverEffects(state.config.hover_effects);
        toggleAnimations(state.config.animations);
    }

    // 更新网格列数
    function updateGridColumns(columns) {
        document.documentElement.style.setProperty('--grid-columns', columns);
    }

    // 切换悬停效果
    function toggleHoverEffects(enabled) {
        const gallery = document.querySelector('.gallery');
        if (gallery) {
            gallery.classList.toggle('no-hover', !enabled);
        }
    }

    // 切换动画效果
    function toggleAnimations(enabled) {
        document.body.classList.toggle('no-animations', !enabled);
    }

    // 切换文件名显示
    function toggleFilenames(show) {
        document.querySelectorAll('.filename').forEach(el => {
            el.style.display = show ? 'block' : 'none';
        });
    }

    // 更新筛选计数
    function updateFilteredCount(count) {
        const filteredCountEl = document.getElementById('filtered-count');
        if (filteredCountEl && count < state.images.length) {
            filteredCountEl.textContent = `显示 ${count} 张`;
        } else {
            filteredCountEl.textContent = '';
        }
    }

    // 导出到全局
    window.Gallery = {
        state,
        updateFilteredCount,
        loadAllImages
    };

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
