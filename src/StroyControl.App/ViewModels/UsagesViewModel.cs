using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Windows.Data;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StroyControl.App.Localization;
using StroyControl.App.Services;
using StroyControl.Core.Entities;
using StroyControl.Core.Interfaces;
using StroyControl.Core.Services;

namespace StroyControl.App.ViewModels;

/// <summary>Фактические списания материалов на объекты (акты расхода).</summary>
public sealed partial class UsagesViewModel : ViewModelBase
{
    public const string AllProjects = "Все объекты";

    private readonly IUsageRepository _usages;
    private readonly IProjectRepository _projects;
    private readonly IMaterialRepository _materials;
    private readonly IEstimateRepository _estimates;
    private readonly IDialogService _dialogs;
    private readonly IToastService _toasts;

    public UsagesViewModel(
        IUsageRepository usages,
        IProjectRepository projects,
        IMaterialRepository materials,
        IEstimateRepository estimates,
        IDialogService dialogs,
        IToastService toasts)
    {
        _usages = usages;
        _projects = projects;
        _materials = materials;
        _estimates = estimates;
        _dialogs = dialogs;
        _toasts = toasts;

        ItemsView = CollectionViewSource.GetDefaultView(Items);
        ItemsView.Filter = FilterItem;

        ProjectFilterOptions.Add(AllProjects);

        Period = new PeriodFilterViewModel(ApplyFilter);
    }

    public override string Title => L.T("Списания");

    public ObservableCollection<MaterialUsage> Items { get; } = new();

    public ObservableCollection<Project> Projects { get; } = new();

    public ObservableCollection<Material> Materials { get; } = new();

    public ObservableCollection<Estimate> Estimates { get; } = new();

    public ObservableCollection<string> ProjectFilterOptions { get; } = new();

    public ICollectionView ItemsView { get; }

    /// <summary>Период списка: списания группируются по месяцу акта расхода.</summary>
    public PeriodFilterViewModel Period { get; }

    /// <summary>
    /// Страница работает только на просмотр: списания формируются актами выполненных работ,
    /// поэтому ручное оформление и правка из журнала отключены.
    /// </summary>
    public string ReadOnlyHint => L.T("Списания формируются актами выполненных работ: журнал доступен только для просмотра, фильтрации и выгрузки.");

    public bool IsEmpty => Items.Count == 0;

    public bool IsFilteredEmpty => Items.Count > 0 && VisibleCount == 0;

    /// <summary>
    /// Итоги считаются по видимым строкам: цифры в шапке должны совпадать с тем, что
    /// показано в списке за выбранный период, иначе пустой ноябрь выглядел бы как
    /// «139 актов, но ни одного документа».
    /// </summary>
    private IReadOnlyList<MaterialUsage> VisibleItems => ItemsView.Cast<MaterialUsage>().ToList();

    public int TotalCount => VisibleItems.Count;

    public string TotalCostDisplay => VisibleItems.Sum(u => u.Cost).ToString("N2") + " BYN";

    public string TotalQuantityDisplay => VisibleItems.Count == 0
        ? "—"
        : VisibleItems.Sum(u => u.Quantity).ToString("N2");

    public int ProjectsCovered => VisibleItems.Select(u => u.ProjectId).Distinct().Count();

    [ObservableProperty]
    private string searchText = string.Empty;

    [ObservableProperty]
    private string selectedProjectFilter = AllProjects;

    [ObservableProperty]
    private int visibleCount;

    [ObservableProperty]
    private MaterialUsage? selectedUsage;

    partial void OnSearchTextChanged(string value) => ApplyFilter();

    partial void OnSelectedProjectFilterChanged(string value) => ApplyFilter();

    public override async Task LoadAsync()
    {
        if (IsBusy) return;

        IsBusy = true;
        var ok = await ExecuteAsync(async () =>
        {
            var usages = await _usages.GetAllWithDetailsAsync();
            var projects = await _projects.GetAllWithEstimatesAsync();
            var materials = await _materials.GetAllWithSupplierAsync();
            var estimates = await _estimates.GetAllWithItemsAsync();

            var previousId = SelectedUsage?.Id;

            Items.Clear();
            foreach (var usage in usages)
                Items.Add(usage);

            Projects.Clear();
            foreach (var project in projects)
                Projects.Add(project);

            Materials.Clear();
            foreach (var material in materials.Where(m => m.IsActive))
                Materials.Add(material);

            Estimates.Clear();
            foreach (var estimate in estimates)
                Estimates.Add(estimate);

            // Очистка списка обнуляет SelectedProjectFilter (привязка ComboBox TwoWay) —
            // запоминаем выбор и возвращаем его, иначе таблица фильтруется в пустоту.
            var previousFilter = SelectedProjectFilter;

            ProjectFilterOptions.Clear();
            ProjectFilterOptions.Add(AllProjects);
            foreach (var project in projects)
                ProjectFilterOptions.Add(project.Name);

            SelectedProjectFilter = !string.IsNullOrWhiteSpace(previousFilter) && ProjectFilterOptions.Contains(previousFilter)
                ? previousFilter
                : AllProjects;

            Period.Rebuild(Items.Select(u => (DateTime?)u.Date));
            ItemsView.Refresh();

            SelectedUsage = Items.FirstOrDefault(u => u.Id == previousId) ?? Items.FirstOrDefault();
            UpdateStatistics();
        }, "Не удалось загрузить списания.");

        IsBusy = false;

        if (!ok && ErrorMessage is not null)
            _toasts.Error("Списания", ErrorMessage);
    }

    /// <summary>
    /// Печать акта списания: по выбранной в списке строке или по переданной
    /// контекстным меню. Печатная форма собирается из сохранённых данных,
    /// поэтому акт можно распечатать повторно в любой момент.
    /// </summary>
    [RelayCommand]
    private void PrintAct(MaterialUsage? usage)
    {
        var target = usage ?? SelectedUsage;
        if (target is null)
        {
            _toasts.Info("Акт списания", "Выберите списание в списке.");
            return;
        }

        try
        {
            _dialogs.ShowUsageAct(target);
        }
        catch (Exception ex)
        {
            _toasts.Error("Не удалось открыть акт списания", ex.Message);
        }
    }

    private bool FilterItem(object item)
    {
        if (item is not MaterialUsage usage) return false;

        if (!string.IsNullOrWhiteSpace(SearchText))
        {
            var term = SearchText.Trim();
            var matches = usage.DocumentNumber.Contains(term, StringComparison.OrdinalIgnoreCase)
                          || usage.MaterialName.Contains(term, StringComparison.OrdinalIgnoreCase)
                          || usage.ProjectName.Contains(term, StringComparison.OrdinalIgnoreCase)
                          || usage.AuthorName.Contains(term, StringComparison.OrdinalIgnoreCase);
            if (!matches) return false;
        }

        if (!Period.Matches(usage.Date)) return false;

        return string.IsNullOrWhiteSpace(SelectedProjectFilter) || SelectedProjectFilter == AllProjects
               || usage.ProjectName == SelectedProjectFilter;
    }

    private void ApplyFilter()
    {
        ItemsView.Refresh();
        UpdateStatistics();
    }

    private void UpdateStatistics()
    {
        VisibleCount = ItemsView.Cast<object>().Count();
        OnPropertyChanged(nameof(TotalCount));
        OnPropertyChanged(nameof(TotalCostDisplay));
        OnPropertyChanged(nameof(TotalQuantityDisplay));
        OnPropertyChanged(nameof(ProjectsCovered));
        OnPropertyChanged(nameof(IsEmpty));
        OnPropertyChanged(nameof(IsFilteredEmpty));
    }
}
