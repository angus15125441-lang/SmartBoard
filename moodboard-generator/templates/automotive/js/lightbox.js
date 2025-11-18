/**
 * Lightbox Logic
 * 灯箱查看功能 - 全屏图片查看、键盘导航
 */

(function() {
    'use strict';

    let currentIndex = 0;
    let galleryItems = [];

    // 初始化
    function init() {
        galleryItems = Array.from(document.querySelectorAll('.gallery-item'));

        initLightboxTriggers();
        initLightboxControls();
        initKeyboardNavigation();
    }

    // 初始化灯箱触发器（点击图片）
    function initLightboxTriggers() {
        galleryItems.forEach((item, index) => {
            const img = item.querySelector('.gallery-image');
            if (img) {
                img.addEventListener('click', () => {
                    openLightbox(index);
                });
            }
        });
    }

    // 初始化灯箱控制按钮
    function initLightboxControls() {
        const lightbox = document.getElementById('lightbox');
        const closeBtn = document.getElementById('lightbox-close');
        const prevBtn = document.getElementById('lightbox-prev');
        const nextBtn = document.getElementById('lightbox-next');

        // 关闭按钮
        if (closeBtn) {
            closeBtn.addEventListener('click', closeLightbox);
        }

        // 点击背景关闭
        if (lightbox) {
            lightbox.addEventListener('click', (e) => {
                if (e.target === lightbox) {
                    closeLightbox();
                }
            });
        }

        // 上一张
        if (prevBtn) {
            prevBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                navigate(-1);
            });
        }

        // 下一张
        if (nextBtn) {
            nextBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                navigate(1);
            });
        }
    }

    // 初始化键盘导航
    function initKeyboardNavigation() {
        document.addEventListener('keydown', (e) => {
            const lightbox = document.getElementById('lightbox');
            if (!lightbox || !lightbox.classList.contains('active')) {
                return;
            }

            switch (e.key) {
                case 'Escape':
                    closeLightbox();
                    break;
                case 'ArrowLeft':
                    navigate(-1);
                    break;
                case 'ArrowRight':
                    navigate(1);
                    break;
            }
        });
    }

    // 打开灯箱
    function openLightbox(index) {
        // 过滤掉隐藏的项目
        const visibleItems = galleryItems.filter(item => item.style.display !== 'none');

        if (visibleItems.length === 0) {
            return;
        }

        // 找到在可见项目中的索引
        const visibleIndex = visibleItems.indexOf(galleryItems[index]);
        if (visibleIndex === -1) {
            // 如果点击的项目被隐藏了，不打开灯箱
            return;
        }

        currentIndex = index;

        const lightbox = document.getElementById('lightbox');
        const lightboxImage = document.getElementById('lightbox-image');

        if (!lightbox || !lightboxImage) {
            return;
        }

        // 获取图片信息
        const item = galleryItems[currentIndex];
        const img = item.querySelector('.gallery-image');
        const fullSrc = img.dataset.full || img.src;

        // 显示灯箱
        lightbox.classList.add('active');
        document.body.style.overflow = 'hidden'; // 禁止页面滚动

        // 加载大图
        lightboxImage.src = fullSrc;

        // 更新图片信息
        updateLightboxInfo(item);
    }

    // 关闭灯箱
    function closeLightbox() {
        const lightbox = document.getElementById('lightbox');
        if (lightbox) {
            lightbox.classList.remove('active');
            document.body.style.overflow = ''; // 恢复页面滚动
        }
    }

    // 导航到上一张/下一张
    function navigate(direction) {
        // 只在可见的项目中导航
        const visibleItems = galleryItems.filter(item => item.style.display !== 'none');

        if (visibleItems.length === 0) {
            return;
        }

        // 找到当前项目在可见项目中的位置
        const currentVisibleIndex = visibleItems.indexOf(galleryItems[currentIndex]);

        // 计算新的可见索引
        let newVisibleIndex = (currentVisibleIndex + direction + visibleItems.length) % visibleItems.length;

        // 找到新项目在所有项目中的索引
        const newItem = visibleItems[newVisibleIndex];
        const newIndex = galleryItems.indexOf(newItem);

        // 打开新的图片
        openLightbox(newIndex);
    }

    // 更新灯箱信息
    function updateLightboxInfo(item) {
        const lightboxInfo = document.getElementById('lightbox-info');
        if (!lightboxInfo) {
            return;
        }

        // 获取数据
        const filename = item.dataset.filename || '';
        const category = item.dataset.category || '';
        const brand = item.dataset.brand || '';
        const tags = item.dataset.tags ? item.dataset.tags.split(',') : [];

        // 更新标题
        const titleEl = lightboxInfo.querySelector('.lightbox-title');
        if (titleEl) {
            titleEl.textContent = filename.replace(/\.[^/.]+$/, ''); // 去掉扩展名
        }

        // 更新元数据
        const metaEl = lightboxInfo.querySelector('.lightbox-meta');
        if (metaEl) {
            let metaHTML = '';

            if (category) {
                metaHTML += `<span class="lightbox-category">${category}</span>`;
            }

            if (brand) {
                metaHTML += `<span class="lightbox-brand">${brand}</span>`;
            }

            // 获取图片尺寸信息
            const img = item.querySelector('.gallery-image');
            if (img) {
                const imgInfo = item.querySelector('.image-info');
                if (imgInfo) {
                    metaHTML += `<span class="lightbox-size">${imgInfo.textContent}</span>`;
                }
            }

            metaEl.innerHTML = metaHTML;
        }

        // 更新标签
        const tagsEl = lightboxInfo.querySelector('.lightbox-tags');
        if (tagsEl && tags.length > 0) {
            const tagsHTML = tags
                .filter(tag => tag.trim())
                .map(tag => `<span class="meta-item">${tag.trim()}</span>`)
                .join('');
            tagsEl.innerHTML = tagsHTML;
        } else if (tagsEl) {
            tagsEl.innerHTML = '';
        }
    }

    // 导出到全局
    window.Lightbox = {
        open: openLightbox,
        close: closeLightbox,
        navigate
    };

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
