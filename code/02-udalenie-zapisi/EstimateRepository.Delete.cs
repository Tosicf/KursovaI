// src/StroyControl.Data/Repositories/EstimateRepository.cs
// Листинг 3.4 пояснительной записки «СтройКонтроль».
// Файл можно править напрямую: он повторяет код рабочего решения.
// ------------------------------------------------------------------

// ============================================================================
// Фрагмент класса EstimateRepository: удаление записи сметы.
// Полный текст класса — в src/StroyControl.Data/Repositories/EstimateRepository.cs
// ============================================================================
using StroyControl.Core.Enums;
using StroyControl.Core.Exceptions;
using StroyControl.Core.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace StroyControl.Data.Repositories;

public sealed partial class EstimateRepository : RepositoryBase<Estimate>, IEstimateRepository
{
    public async Task DeleteItemAsync(int itemId, CancellationToken cancellationToken = default)
    {
        await using var db = await Factory.CreateDbContextAsync(cancellationToken);
        var entity = await db.EstimateItems.FirstOrDefaultAsync(i => i.Id == itemId, cancellationToken);
        if (entity is null) return;

        var estimate = await db.Estimates.AsNoTracking()
                           .FirstOrDefaultAsync(e => e.Id == entity.EstimateId, cancellationToken)
                       ?? throw new AppException("Смета не найдена или удалена другим пользователем.");

        EnsureDraft(estimate.Status, estimate.Number);

        db.EstimateItems.Remove(entity);
        await SaveAsync(db, cancellationToken, "Не удалось удалить позицию сметы.");
        _log.Info("Сметы", $"Смета {estimate.Number}: удалена позиция #{itemId}");
    }

    /// <summary>
    /// Черновик можно удалить, подтверждённую смету — нет: иначе исчезла бы
    /// история, на которой построен анализ отклонений.
    /// </summary>
    public override async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        await using var db = await Factory.CreateDbContextAsync(cancellationToken);
        var entity = await db.Estimates.FirstOrDefaultAsync(e => e.Id == id, cancellationToken);
        if (entity is null) return;

        EnsureDraft(entity.Status, entity.Number);

        db.Estimates.Remove(entity);
        await SaveAsync(db, cancellationToken, "Не удалось удалить запись: на неё ссылаются связанные документы.");
        _log.Info("Сметы", $"Удалён черновик сметы {entity.Number}");
    }

    /// <summary>Проверка состояния документа до любой попытки изменения.</summary>
    private void EnsureDraft(EstimateStatus status, string number)
    {
        if (status == EstimateStatus.Draft) return;

        _log.Warning("Сметы", $"Заблокирована попытка изменить смету {number} в состоянии «{status.ToDisplayName()}»");

        throw new AppException(status == EstimateStatus.Archived ? ArchivedMessage : LockedMessage);
    }
}
