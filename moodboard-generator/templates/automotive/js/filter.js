/**
 * Filter & Search Logic
 * 筛选和搜索功能
 */

(function() {
    'use strict';

    let currentCategory = 'all';
    let currentSearchQuery = '';

    // 初始化
    function init() {
        initCategoryFilter();
        initSearch();
    }

    // 初始化分类筛选
    function initCategoryFilter() {
        const filterButtons = document.querySelectorAll('.filter-btn');

        filterButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                const category = btn.dataset.category;

                // 更新按钮状态
                filterButtons.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');

                // 应用筛选
                currentCategory = category;
                applyFilters();
            });
        });
    }

    // 初始化搜索功能
    function initSearch() {
        const searchInput = document.getElementById('search');

        if (searchInput) {
            // 实时搜索（防抖）
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    currentSearchQuery = e.target.value.toLowerCase().trim();
                    applyFilters();
                }, 300); // 300ms 防抖延迟
            });
        }
    }

    // 应用所有筛选条件
    function applyFilters() {
        const galleryItems = document.querySelectorAll('.gallery-item');
        const emptyState = document.getElementById('empty-state');
        let visibleCount = 0;

        galleryItems.forEach(item => {
            const shouldShow = itemMatchesFilters(item);

            if (shouldShow) {
                item.style.display = 'block';
                visibleCount++;
            } else {
                item.style.display = 'none';
            }
        });

        // 显示/隐藏空状态
        if (emptyState) {
            emptyState.style.display = visibleCount === 0 ? 'block' : 'none';
        }

        // 更新统计
        if (window.Gallery) {
            window.Gallery.updateFilteredCount(visibleCount);
        }
    }

    // 检查项目是否匹配筛选条件
    function itemMatchesFilters(item) {
        // 分类筛选
        if (!matchesCategory(item)) {
            return false;
        }

        // 搜索筛选
        if (!matchesSearch(item)) {
            return false;
        }

        return true;
    }

    // 检查分类匹配
    function matchesCategory(item) {
        if (currentCategory === 'all') {
            return true;
        }

        const itemCategory = item.dataset.category;
        return itemCategory === currentCategory;
    }

    // 检查搜索匹配
    function matchesSearch(item) {
        if (!currentSearchQuery) {
            return true;
        }

        // 搜索文件名
        const filename = item.dataset.filename?.toLowerCase() || '';
        if (filename.includes(currentSearchQuery)) {
            return true;
        }

        // 搜索分类
        const category = item.dataset.category?.toLowerCase() || '';
        if (category.includes(currentSearchQuery)) {
            return true;
        }

        // 搜索品牌
        const brand = item.dataset.brand?.toLowerCase() || '';
        if (brand.includes(currentSearchQuery)) {
            return true;
        }

        // 搜索标签
        const tags = item.dataset.tags?.toLowerCase() || '';
        if (tags.includes(currentSearchQuery)) {
            return true;
        }

        return false;
    }

    // 重置筛选
    function resetFilters() {
        currentCategory = 'all';
        currentSearchQuery = '';

        // 重置分类按钮
        const filterButtons = document.querySelectorAll('.filter-btn');
        filterButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.category === 'all');
        });

        // 重置搜索框
        const searchInput = document.getElementById('search');
        if (searchInput) {
            searchInput.value = '';
        }

        // 应用筛选
        applyFilters();
    }

    // 导出到全局
    window.Filter = {
        applyFilters,
        resetFilters
    };

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
