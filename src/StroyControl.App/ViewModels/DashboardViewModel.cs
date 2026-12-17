using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StroyControl.App.Localization;
using StroyControl.App.Services;
using StroyControl.Core.Dtos;
using StroyControl.Core.Interfaces;
using StroyControl.Core.Services;

namespace StroyControl.App.ViewModels;

/// <summary>Главная панель: KPI, исполнение смет по объектам, остатки и лента операций.</summary>
public sealed partial class DashboardViewModel : ViewModelBase
{
    private readonly IDashboardService _dashboardService;
    private readonly IToastService _toasts;
    private readonly ISessionService _session;
    private readonly IMaterialRepository _materials;
    private readonly ISupplierRepository _suppliers;
    private readonly IProjectRepository _projects;
    private readonly IDeliveryRepository _deliveries;
    private readonly IInventoryService _inventory;
    private readonly IDialogService _dialogs;

    public DashboardViewModel(
        IDashboardService dashboardService,
        IToastService toasts,
        ISessionService session,
        IMaterialRepository materials,
        ISupplierRepository suppliers,
        IProjectRepository projects,
        IDeliveryRepository deliveries,
        IInventoryService inventory,
        IDialogService dialogs)
    {
        _dashboardService = dashboardService;
        _toasts = toasts;
        _session = session;
        _materials = materials;
        _suppliers = suppliers;
        _projects = projects;
        _deliveries = deliveries;
        _inventory = inventory;
        _dialogs = dialogs;

        Period = new PeriodFilterViewModel(ReloadForPeriod);
    }

    public override string Title => L.T("Панель управления");

    /// <summary>
    /// Период панели. Главная страница всегда показывает один месяц (или все месяцы),
    /// поэтому при росте числа объектов она не разрастается.
    /// </summary>
    public PeriodFilterViewModel Period { get; }

    public string Greeting
    {
        get
        {
            var hour = DateTime.Now.Hour;
            var hello = hour switch
            {
                < 6 => "Доброй ночи",
                < 12 => "Доброе утро",
                < 18 => "Добрый день",
                _ => "Добрый вечер"
            };
            var name = _session.CurrentUser?.DisplayName.Split(' ').Skip(1).FirstOrDefault()
                       ?? L.T("коллега");
            return L.F("{0}, {1}!", L.T(hello), name);
        }
    }

    public string TodayDisplay =>
        DateTime.Now.ToString("dddd, d MMMM yyyy", LocalizationService.Instance.DateCulture);

    public string DeviationCaption => Data is null
        ? string.Empty
        : L.F("факт против сметы: {0}", L.T(Data.DeviationDirection));

    /// <summary>Подпись периода для заголовков блоков панели.</summary>
    public string PeriodCaption => Period.FilterCaption;

    /// <summary>Подпись накопленных показателей: бюджет объектов считается на конец месяца.</summary>
    public string BalanceCaption => Period.BalanceCaption;

    /// <summary>Сколько объектов показано и сколько всего попало в выбранный месяц.</summary>
    public string BudgetCaption => Data is null
        ? string.Empty
        : Data.BudgetRowsTotal > Data.ProjectBudgets.Count
            ? L.F("{0}: показаны {1} из {2} объектов, остальные — в разделе «Объекты»",
                  BalanceCaption, Data.ProjectBudgets.Count, Data.BudgetRowsTotal)
            : L.F("{0}: {1} объектов", BalanceCaption, Data.BudgetRowsTotal);

    [ObservableProperty]
    private DashboardData? data;

    partial void OnDataChanged(DashboardData? value)
    {
        OnPropertyChanged(nameof(DeviationCaption));
        OnPropertyChanged(nameof(PlannedCaption));
        OnPropertyChanged(nameof(ActualCaption));
        OnPropertyChanged(nameof(HasStockAlerts));
        OnPropertyChanged(nameof(MaterialsSummary));
        OnPropertyChanged(nameof(LowStockCaption));
        OnPropertyChanged(nameof(BudgetCaption));
        OnPropertyChanged(nameof(PeriodCaption));
        OnPropertyChanged(nameof(BalanceCaption));
    }

    public bool HasStockAlerts => Data is { StockAlerts.Count: > 0 };

    public string LowStockCaption => Data is null
        ? string.Empty
        : L.F("{0} позиций ниже минимального запаса", Data.LowStockCount);

    public string PlannedCaption => L.F("{0}: план по сметам", BalanceCaption);

    public string ActualCaption => Data is null
        ? string.Empty
        : L.F("{0}: {1} {2:N1} % к смете", BalanceCaption, L.T(Data.DeviationDirection),
              Math.Abs(Data.DeviationPercent));

    public string MaterialsSummary => Data is null
        ? string.Empty
        : L.F("{0} позиций · {1} списаний · {2} поступлений",
              Data.MaterialsCount, Data.UsagesCount, Data.DeliveriesCount);

    /// <summary>Роль может оформлять поступления (Снабженец, Прораб, Администратор, Инженер).</summary>
    public bool CanPurchase => _session.CanEditDeliveries;

    /// <summary>
    /// Закупка по дефициту: открывает накладную с уже заполненными строками —
    /// материалы ниже минимума и количество до двух минимумов.
    /// </summary>
    [RelayCommand]
    private async Task PurchaseDeficitAsync()
    {
        if (!CanPurchase)
        {
            _toasts.Info(L.T("Недостаточно прав"),
                L.T("Оформлять поступления может снабженец, прораб или администратор."));
            return;
        }

        try
        {
            var materials = await _materials.GetAllWithSupplierAsync();
            var deficit = PurchasePlanner.Deficit(materials);

            if (deficit.Count == 0)
            {
                _toasts.Info(L.T("Дефицита нет"),
                    L.T("Все материалы обеспечены запасом не ниже минимума."));
                return;
            }

            var suppliers = await _suppliers.GetAllAsync();
            var projects = await _projects.GetAllAsync();

            var numbers = await _deliveries.GetNumbersAsync(DateTime.Today);
            var number = DeliveryNumbers.Next(numbers, DateTime.Today);

            var delivery = _dialogs.EditDelivery(null, suppliers, projects, materials, deficit, number);
            if (delivery is null) return;

            var saved = await _inventory.CreateDeliveryAsync(delivery);

            _toasts.Success(L.T("Поступление оформлено"),
                L.F("{0} · {1} поз. · {2:N2} BYN", saved.Number, saved.ItemsCount, saved.Total));
            await LoadAsync();

            // Счёт-фактура по сохранённой накладной: печать, PDF или закрыть.
            var full = await _deliveries.GetWithItemsAsync(saved.Id) ?? saved;
            _dialogs.ShowPurchaseReceipt(full);
        }
        catch (Exception ex)
        {
            _toasts.Error(L.T("Не удалось оформить поступление"), ex.Message);
        }
    }

    public override async Task LoadAsync()
    {
        if (IsBusy) return;

        IsBusy = true;
        var ok = await ExecuteAsync(
            async () => Data = await _dashboardService.LoadAsync(Period.Filter),
            "Не удалось загрузить панель.");
        IsBusy = false;

        // Список месяцев строится по всем документам, поэтому выбор периода не теряется.
        if (Data is not null)
            Period.Rebuild(Data.PeriodMonths.Select(m => (DateTime?)m));

        if (!ok && ErrorMessage is not null)
            _toasts.Error(L.T("Панель управления"), ErrorMessage);
    }

    /// <summary>Смена месяца в фильтре перезагружает показатели панели.</summary>
    private void ReloadForPeriod()
    {
        OnPropertyChanged(nameof(PeriodCaption));
        OnPropertyChanged(nameof(BalanceCaption));
        OnPropertyChanged(nameof(BudgetCaption));

        if (IsBusy) return;
        _ = LoadAsync();
    }
}
