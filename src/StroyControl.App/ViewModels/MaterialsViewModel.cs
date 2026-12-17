using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Windows.Data;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StroyControl.App.Localization;
using StroyControl.App.Services;
using StroyControl.Core.Dtos;
using StroyControl.Core.Entities;
using StroyControl.Core.Interfaces;
using StroyControl.Core.Services;

namespace StroyControl.App.ViewModels;

/// <summary>Справочник строительных материалов: поиск, фильтры и полный CRUD.</summary>
public sealed partial class MaterialsViewModel : ViewModelBase
{
    public const string AllCategories = "Все категории";
    public const string AllItemsFilter = "Все материалы";
    public const string LowStockFilter = "Ниже минимума";
    public const string OutOfStockFilter = "Нет на складе";
    public const string InactiveFilter = "Неактивные";

    private readonly IMaterialRepository _materials;
    private readonly ISupplierRepository _suppliers;
    private readonly IProjectRepository _projects;
    private readonly IDeliveryRepository _deliveries;
    private readonly IInventoryService _inventory;
    private readonly IMinStockService _minStock;
    private readonly IDialogService _dialogs;
    private readonly IToastService _toasts;
    private readonly ISessionService _session;

    public MaterialsViewModel(
        IMaterialRepository materials,
        ISupplierRepository suppliers,
        IProjectRepository projects,
        IDeliveryRepository deliveries,
        IInventoryService inventory,
        IMinStockService minStock,
        IDialogService dialogs,
        IToastService toasts,
        ISessionService session)
    {
        _materials = materials;
        _suppliers = suppliers;
        _projects = projects;
        _deliveries = deliveries;
        _inventory = inventory;
        _minStock = minStock;
        _dialogs = dialogs;
        _toasts = toasts;
        _session = session;

        ItemsView = CollectionViewSource.GetDefaultView(Items);
        ItemsView.Filter = FilterItem;

        Categories.Add(AllCategories);
        StockFilters.Add(AllItemsFilter);
        StockFilters.Add(LowStockFilter);
        StockFilters.Add(OutOfStockFilter);
        StockFilters.Add(InactiveFilter);
    }

    public override string Title => L.T("Материалы");

    public ObservableCollection<Material> Items { get; } = new();

    public ObservableCollection<Supplier> SupplierOptions { get; } = new();

    public ObservableCollection<string> Categories { get; } = new();

    public ObservableCollection<string> StockFilters { get; } = new();

    public ICollectionView ItemsView { get; }

    public bool CanEdit => _session.CanEditMaterials;

    /// <summary>Оформлять поступления могут снабженец, прораб, администратор и инженер.</summary>
    public bool CanPurchase => _session.CanEditDeliveries;


    public bool IsEmpty => Items.Count == 0;

    public bool IsFilteredEmpty => Items.Count > 0 && VisibleCount == 0;

    public int TotalCount => Items.Count;

    public string StockValueDisplay => Items.Sum(i => i.StockValue).ToString("N2") + " BYN";

    [ObservableProperty]
    private string searchText = string.Empty;

    [ObservableProperty]
    private string selectedCategory = AllCategories;

    [ObservableProperty]
    private string selectedStockFilter = AllItemsFilter;

    [ObservableProperty]
    private int visibleCount;

    [ObservableProperty]
    private int lowStockCount;

    [ObservableProperty]
    private Material? selectedMaterial;

    partial void OnSearchTextChanged(string value) => ApplyFilters();

    partial void OnSelectedCategoryChanged(string value) => ApplyFilters();

    partial void OnSelectedStockFilterChanged(string value) => ApplyFilters();

    partial void OnSelectedMaterialChanged(Material? value)
    {
        OnPropertyChanged(nameof(HasSelection));
    }

    public bool HasSelection => SelectedMaterial is not null;

    public override async Task LoadAsync()
    {
        if (IsBusy) return;

        IsBusy = true;
        var ok = await ExecuteAsync(async () =>
        {
            // Минимальный запас — расчётная величина: перед показом списка сверяем его
            // со сметами и текущими остатками, чтобы пользователь всегда видел актуальные значения.
            if (CanEdit)
                await TrySyncMinStockAsync();

            var materials = await _materials.GetAllWithSupplierAsync();
            var suppliers = await _suppliers.GetAllAsync();
            var categories = await _materials.GetCategoriesAsync();

            Items.Clear();
            foreach (var material in materials)
                Items.Add(material);

            SupplierOptions.Clear();
            foreach (var supplier in suppliers)
                SupplierOptions.Add(supplier);

            // Очистка списка обнуляет SelectedCategory (привязка ComboBox TwoWay) — возвращаем выбор.
            var previousCategory = SelectedCategory;

            Categories.Clear();
            Categories.Add(AllCategories);
            foreach (var category in categories.Where(c => !string.IsNullOrWhiteSpace(c)))
                Categories.Add(category);

            SelectedCategory = !string.IsNullOrWhiteSpace(previousCategory) && Categories.Contains(previousCategory)
                ? previousCategory
                : AllCategories;

            UpdateStatistics();
        }, L.T("Не удалось загрузить справочник материалов."));

        IsBusy = false;

        if (!ok && ErrorMessage is not null)
            _toasts.Error(L.T("Материалы"), ErrorMessage);
    }

    /// <summary>
    /// Оформляет поступление по материалам, которые ниже минимума: строки накладной
    /// уже заполнены, количество рассчитано до двух минимумов.
    /// </summary>
    [RelayCommand]
    private async Task PurchaseDeficitAsync()
    {
        if (!CanPurchase)
        {
            _toasts.Info(L.T("Недостаточно прав"), L.T("Оформлять поступления может снабженец, прораб или администратор."));
            return;
        }

        try
        {
            var materials = await _materials.GetAllWithSupplierAsync();
            var deficit = PurchasePlanner.Deficit(materials);

            if (deficit.Count == 0)
            {
                _toasts.Info(L.T("Дефицита нет"), L.T("Все материалы обеспечены запасом не ниже минимума."));
                return;
            }

            var suppliers = await _suppliers.GetAllAsync();
            var projects = await _projects.GetAllAsync();

            var numbers = await _deliveries.GetNumbersAsync(DateTime.Today);
            var number = DeliveryNumbers.Next(numbers, DateTime.Today);

            var delivery = _dialogs.EditDelivery(null, suppliers, projects, materials, deficit, number);
            if (delivery is null) return;

            var saved = await _inventory.CreateDeliveryAsync(delivery);

            _toasts.Success(L.T("Поступление оформлено"), L.F("{0} · {1} поз. · {2:N2} BYN", saved.Number, saved.ItemsCount, saved.Total));
            await LoadAsync();

            // Печатаем счёт-фактуру по сохранённой накладной (с наименованиями и поставщиком).
            var full = await _deliveries.GetWithItemsAsync(saved.Id) ?? saved;
            _dialogs.ShowPurchaseReceipt(full);
        }
        catch (Exception ex)
        {
            _toasts.Error(L.T("Не удалось оформить поступление"), ex.Message);
        }
    }

    [RelayCommand]
    private async Task AddAsync()
    {
        if (!CanEdit)
        {
            _toasts.Info(L.T("Недостаточно прав"), L.T("Роль «Бухгалтер» работает в режиме просмотра."));
            return;
        }

        var entity = _dialogs.EditMaterial(null, SupplierOptions, Categories.Skip(1).ToList());
        if (entity is null) return;

        // Навигация не заполняется до сохранения: EF Core не должен тянуть
        // связанного поставщика в граф изменений.
        Items.Insert(0, entity);
        UpdateStatistics();

        try
        {
            await _materials.AddAsync(entity);

            entity.Supplier = SupplierOptions.FirstOrDefault(s => s.Id == entity.SupplierId);
            var addedIndex = Items.IndexOf(entity);
            if (addedIndex >= 0) Items[addedIndex] = entity;

            _toasts.Success(L.T("Материал добавлен"), $"{entity.Name} · {entity.Price:N2} BYN");
        }
        catch (Exception ex)
        {
            Items.Remove(entity);
            UpdateStatistics();
            _toasts.Error(L.T("Не удалось сохранить материал"), ex.Message);
        }
    }

    [RelayCommand]
    private async Task EditAsync(Material? material)
    {
        if (!CanEdit)
        {
            _toasts.Info(L.T("Недостаточно прав"), L.T("Роль «Бухгалтер» работает в режиме просмотра."));
            return;
        }

        if (material is null) return;

        var updated = _dialogs.EditMaterial(material, SupplierOptions, Categories.Skip(1).ToList());
        if (updated is null) return;

        var index = Items.IndexOf(material);
        if (index < 0) return;

        Items[index] = updated;
        UpdateStatistics();

        try
        {
            await _materials.UpdateAsync(updated);

            updated.Supplier = SupplierOptions.FirstOrDefault(s => s.Id == updated.SupplierId);
            Items[index] = updated;

            _toasts.Success(L.T("Изменения сохранены"), updated.Name);
        }
        catch (Exception ex)
        {
            Items[index] = material;
            UpdateStatistics();
            _toasts.Error(L.T("Не удалось изменить материал"), ex.Message);
        }
    }

    [RelayCommand]
    private async Task DeleteAsync(Material? material)
    {
        if (!CanEdit)
        {
            _toasts.Info(L.T("Недостаточно прав"), L.T("Роль «Бухгалтер» работает в режиме просмотра."));
            return;
        }

        if (material is null) return;

        var confirmed = _dialogs.Confirm(
            L.T("Удалить материал?"),
            $"Материал «{material.Name}» будет удалён из справочника. Позиции смет и документы, ссылающиеся на него, удалить не позволят.",
            L.T("Удалить"));

        if (!confirmed) return;

        var index = Items.IndexOf(material);
        Items.Remove(material);
        UpdateStatistics();

        try
        {
            await _materials.DeleteAsync(material.Id);
            _toasts.Success(L.T("Материал удалён"), material.Name);
        }
        catch (Exception ex)
        {
            if (index >= 0 && index <= Items.Count)
                Items.Insert(index, material);

            UpdateStatistics();
            _toasts.Error(L.T("Не удалось удалить материал"), ex.Message);
        }
    }

    /// <summary>Тихая сверка минимального запаса со сметами (без диалогов и сообщений).</summary>
    private async Task TrySyncMinStockAsync()
    {
        try
        {
            await _minStock.RecalculateAsync();
        }
        catch
        {
            // Расчёт запаса не должен мешать открытию справочника: следующая попытка —
            // при следующем заходе на страницу или по кнопке «Мин. запас по сметам».
        }
    }

    /// <summary>
    /// Пересчитывает минимальный (страховой) запас по потребности смет: минимум равен
    /// большему из двух — недостающему количеству под оставшийся объём работ и
    /// страховому резерву 10 % потребности.
    /// </summary>
    [RelayCommand]
    private async Task RecalculateMinStockAsync()
    {
        if (!CanEdit)
        {
            _toasts.Info(L.T("Недостаточно прав"), L.T("Изменять минимальный запас может администратор или инженер."));
            return;
        }

        try
        {
            var suggestions = await _minStock.BuildSuggestionsAsync();
            var changes = suggestions.Where(s => s.HasChanges).ToList();

            if (suggestions.Count == 0)
            {
                _toasts.Info(L.T("Нет данных по сметам"), L.T("Ни один материал не встречается в действующих сметах."));
                return;
            }

            if (changes.Count == 0)
            {
                _toasts.Info(L.T("Пересчёт не нужен"), L.F("Минимальный запас соответствует сметам по {0} материалам.", suggestions.Count));
                return;
            }

            var increases = changes.Count(c => c.Delta > 0);
            var decreases = changes.Count - increases;

            var message =
                $"Пересчитать минимальный запас по действующим сметам?\n\n" +
                $"Всего материалов в сметах: {suggestions.Count}\n" +
                $"Изменится значений: {changes.Count} (увеличится {increases}, уменьшится {decreases})\n\n" +
                "Минимум = большее из двух: потребность по сметам − остаток на складе " +
                "и страховой резерв 10 % потребности.\n" +
                "Обычно запас пересчитывается автоматически при изменении смет — " +
                "кнопка нужна для разового пересчёта.";

            if (!_dialogs.Confirm(L.T("Минимальный запас по сметам"), message, L.T("Пересчитать"))) return;

            var updated = await _minStock.ApplyAsync(changes);
            _toasts.Success(L.T("Минимальный запас обновлён"), L.F("Изменено материалов: {0}", updated));
            await LoadAsync();
        }
        catch (Exception ex)
        {
            _toasts.Error(L.T("Не удалось пересчитать минимальный запас"), ex.Message);
        }
    }

    [RelayCommand]
    private void ResetFilters()
    {
        SearchText = string.Empty;
        SelectedCategory = AllCategories;
        SelectedStockFilter = AllItemsFilter;
    }

    private bool FilterItem(object item)
    {
        if (item is not Material material) return false;

        if (!string.IsNullOrWhiteSpace(SearchText))
        {
            var term = SearchText.Trim();
            var matches = material.Name.Contains(term, StringComparison.OrdinalIgnoreCase)
                          || material.Code.Contains(term, StringComparison.OrdinalIgnoreCase)
                          || material.Category.Contains(term, StringComparison.OrdinalIgnoreCase);
            if (!matches) return false;
        }

        if (!string.IsNullOrWhiteSpace(SelectedCategory) &&
            !string.Equals(SelectedCategory, AllCategories, StringComparison.OrdinalIgnoreCase) &&
            !string.Equals(material.Category, SelectedCategory, StringComparison.OrdinalIgnoreCase))
            return false;

        return SelectedStockFilter switch
        {
            LowStockFilter => material.IsLowStock && material.IsActive,
            OutOfStockFilter => material.IsOutOfStock,
            InactiveFilter => !material.IsActive,
            _ => true
        };
    }

    private void ApplyFilters()
    {
        ItemsView.Refresh();
        UpdateStatistics();
    }

    private void UpdateStatistics()
    {
        VisibleCount = ItemsView.Cast<object>().Count();
        LowStockCount = Items.Count(i => i.IsLowStock && i.IsActive);

        OnPropertyChanged(nameof(TotalCount));
        OnPropertyChanged(nameof(StockValueDisplay));
        OnPropertyChanged(nameof(IsEmpty));
        OnPropertyChanged(nameof(IsFilteredEmpty));
    }
}
