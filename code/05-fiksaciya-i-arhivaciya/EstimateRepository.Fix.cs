// src/StroyControl.Data/Repositories/EstimateRepository.cs
// Листинг Б.1 пояснительной записки «СтройКонтроль».
// Файл можно править напрямую: он повторяет код рабочего решения.
// ------------------------------------------------------------------

// ============================================================================
// Фрагмент класса EstimateRepository: подтверждение, работа и архив сметы.
// Полный текст класса — в src/StroyControl.Data/Repositories/EstimateRepository.cs
// ============================================================================
using StroyControl.Core.Enums;
using StroyControl.Core.Exceptions;
using StroyControl.Core.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace StroyControl.Data.Repositories;

public sealed partial class EstimateRepository : RepositoryBase<Estimate>, IEstimateRepository
{
    public async Task ConfirmAsync(int estimateId, CancellationToken cancellationToken = default)
    {
        await using var db = await Factory.CreateDbContextAsync(cancellationToken);
        var entity = await db.Estimates.FirstOrDefaultAsync(e => e.Id == estimateId, cancellationToken)
                     ?? throw new AppException("Смета не найдена или удалена другим пользователем.");

        if (entity.Status != EstimateStatus.Draft)
        {
            _log.Warning("Сметы", $"Отказ в подтверждении {entity.Number}: текущее состояние «{entity.StatusDisplay}»");
            throw new AppException(entity.Status == EstimateStatus.Archived
                ? ArchivedMessage
                : "Смета уже подтверждена — повторное подтверждение не требуется.");
        }

        var itemsCount = await db.EstimateItems.CountAsync(i => i.EstimateId == estimateId, cancellationToken);
        if (itemsCount == 0)
            throw new AppException("В смете нет ни одной позиции: подтверждать пустую смету нельзя.");

        entity.Status = EstimateStatus.Approved;
        entity.UpdatedAt = DateTime.Now;

        await SaveAsync(db, cancellationToken, "Не удалось подтвердить смету.");
        _log.Info("Сметы", $"Смета {entity.Number} подтверждена: позиций {itemsCount}, правки заблокированы");
    }

    public async Task StartWorkAsync(int estimateId, CancellationToken cancellationToken = default)
    {
        await using var db = await Factory.CreateDbContextAsync(cancellationToken);
        var entity = await db.Estimates.FirstOrDefaultAsync(e => e.Id == estimateId, cancellationToken)
                     ?? throw new AppException("Смета не найдена или удалена другим пользователем.");

        if (entity.Status != EstimateStatus.Approved)
        {
            _log.Warning("Сметы", $"Отказ в переводе в работу {entity.Number}: текущее состояние «{entity.StatusDisplay}»");

            throw new AppException(entity.Status switch
            {
                EstimateStatus.Archived => "Архивная смета в работу не возвращается.",
                EstimateStatus.InWork => "Смета уже находится в работе.",
                _ => "В работу отправляется только утверждённая смета. Сначала нажмите «Подтвердить»."
            });
        }

        entity.Status = EstimateStatus.InWork;
        entity.UpdatedAt = DateTime.Now;

        await SaveAsync(db, cancellationToken, "Не удалось отправить смету в работу.");
        _log.Info("Сметы", $"Смета {entity.Number} передана в работу: план зафиксирован, факт собирается по актам списания");
    }

    public async Task ArchiveAsync(int estimateId, CancellationToken cancellationToken = default)
    {
        await using var db = await Factory.CreateDbContextAsync(cancellationToken);
        var entity = await db.Estimates.FirstOrDefaultAsync(e => e.Id == estimateId, cancellationToken)
                     ?? throw new AppException("Смета не найдена или удалена другим пользователем.");

        if (entity.Status is not (EstimateStatus.Approved or EstimateStatus.InWork))
        {
            _log.Warning("Сметы", $"Отказ в архивировании {entity.Number}: текущее состояние «{entity.StatusDisplay}»");
            throw new AppException(entity.Status == EstimateStatus.Archived
                ? "Смета уже находится в архиве."
                : "В архив отправляется только утверждённая смета. Сначала нажмите «Подтвердить».");
        }

        entity.Status = EstimateStatus.Archived;
        entity.UpdatedAt = DateTime.Now;

        await SaveAsync(db, cancellationToken, "Не удалось отправить смету в архив.");
        _log.Info("Сметы", $"Смета {entity.Number} отправлена в архив");
    }
}
