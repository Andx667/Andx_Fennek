[ComponentEditorProps(category: "TTT/Fennek", description: "Loads the gun of the weapon station from the spare magazines")]
class TTT_FennekLoaderComponentClass : ScriptComponentClass
{
}

//! The game's reloading needs a gunner whose hands are at the gun. The weapon station is remote-controlled, so this
//! component swaps the magazine after the loading time. It starts by itself when the gun is empty.
class TTT_FennekLoaderComponent : ScriptComponent
{
	[Attribute("10", UIWidgets.EditBox, desc: "Loading time in seconds")]
	protected float m_fLoadingTime;

	[Attribute("0", UIWidgets.EditBox, desc: "Weapon slot index of the gun")]
	protected int m_iGunSlot;

	[RplProp()]
	protected bool m_bLoading;

	protected int m_iLeft; // rounds taken out of the gun, server only

	//------------------------------------------------------------------------------------------------
	bool IsLoading()
	{
		return m_bLoading;
	}

	//------------------------------------------------------------------------------------------------
	BaseMagazineComponent GetGunMagazine()
	{
		array<Managed> slots = {};
		GetOwner().FindComponents(WeaponSlotComponent, slots);
		foreach (Managed found : slots)
		{
			WeaponSlotComponent slot = WeaponSlotComponent.Cast(found);
			if (slot && slot.GetWeaponSlotIndex() == m_iGunSlot)
				return slot.GetCurrentMagazine();
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	//! \return spare magazine with rounds in it
	BaseMagazineComponent FindSpare()
	{
		BaseInventoryStorageComponent storage = BaseInventoryStorageComponent.Cast(GetOwner().FindComponent(SCR_UniversalInventoryStorageComponent));
		if (!storage)
			return null;

		array<IEntity> items = {};
		storage.GetAll(items);
		foreach (IEntity item : items)
		{
			BaseMagazineComponent magazine = BaseMagazineComponent.Cast(item.FindComponent(BaseMagazineComponent));
			if (magazine && magazine.GetAmmoCount() > 0)
				return magazine;
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	bool CanLoad()
	{
		BaseMagazineComponent gun = GetGunMagazine();
		return !m_bLoading && gun && gun.GetAmmoCount() < gun.GetMaxAmmoCount() && FindSpare();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: start loading
	void Load()
	{
		if (!Replication.IsServer() || !CanLoad())
			return;

		BaseMagazineComponent gun = GetGunMagazine();
		m_iLeft = gun.GetAmmoCount();
		gun.SetAmmoCount(0);
		m_bLoading = true;
		Replication.BumpMe();
		GetGame().GetCallqueue().CallLater(FinishLoading, m_fLoadingTime * 1000);
	}

	//------------------------------------------------------------------------------------------------
	protected void FinishLoading()
	{
		m_bLoading = false;
		Replication.BumpMe();

		BaseMagazineComponent gun = GetGunMagazine();
		BaseMagazineComponent spare = FindSpare();
		if (!gun || !spare)
			return;

		gun.SetAmmoCount(spare.GetAmmoCount());
		if (m_iLeft > 0)
			spare.SetAmmoCount(m_iLeft);
		else
			RplComponent.DeleteRplEntity(spare.GetOwner(), false);
	}

	//------------------------------------------------------------------------------------------------
	protected void Check()
	{
		BaseMagazineComponent gun = GetGunMagazine();
		if (gun && gun.GetAmmoCount() == 0)
			Load();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Check, 1000, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
		{
			GetGame().GetCallqueue().Remove(Check);
			GetGame().GetCallqueue().Remove(FinishLoading);
		}

		super.OnDelete(owner);
	}
}

//! Seat action: load a full magazine before the current one is empty
class TTT_FennekLoadAction : ScriptedUserAction
{
	protected TTT_FennekLoaderComponent m_Loader;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Loader = TTT_FennekLoaderComponent.Cast(pOwnerEntity.FindComponent(TTT_FennekLoaderComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Loader && (m_Loader.IsLoading() || m_Loader.CanLoad());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return m_Loader && m_Loader.CanLoad();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Loader)
			m_Loader.Load();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = "Load weapon station";
		if (m_Loader && m_Loader.IsLoading())
			outName = "Loading ...";

		return true;
	}
}
