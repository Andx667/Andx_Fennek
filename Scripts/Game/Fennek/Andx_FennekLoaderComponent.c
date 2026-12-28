[ComponentEditorProps(category: "Andx/Fennek", description: "Loads the gun of the weapon station from the spare magazines")]
class Andx_FennekLoaderComponentClass : ScriptComponentClass
{
}

//! The game's reloading needs a gunner whose hands are at the gun. The weapon station is remote-controlled, so this
//! component swaps the magazine after the loading time. It starts by itself when the gun is empty.
class Andx_FennekLoaderComponent : ScriptComponent
{
	[Attribute("10", UIWidgets.EditBox, desc: "Loading time in seconds")]
	protected float m_fLoadingTime;

	[Attribute("0", UIWidgets.EditBox, desc: "Weapon slot index of the gun")]
	protected int m_iGunSlot;

	[Attribute("", UIWidgets.EditBox, desc: "Way of the belt on this station, seen from the gun: x y z x y z ... (the game reads lists of points in prefabs wrongly)")]
	protected string m_sBeltPath;

	[RplProp()]
	protected bool m_bLoading;

	protected int m_iLeft; // rounds taken out of the gun, server only

	//------------------------------------------------------------------------------------------------
	bool IsLoading()
	{
		return m_bLoading;
	}

	//------------------------------------------------------------------------------------------------
	float GetLoadingTime()
	{
		return m_fLoadingTime;
	}

	//------------------------------------------------------------------------------------------------
	string GetBeltPath()
	{
		return m_sBeltPath;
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
	//! Spare magazines on board, also empty ones: they stay there to be refilled
	array<BaseMagazineComponent> GetSpares()
	{
		array<BaseMagazineComponent> spares = {};
		BaseInventoryStorageComponent storage = BaseInventoryStorageComponent.Cast(GetOwner().FindComponent(SCR_UniversalInventoryStorageComponent));
		if (!storage)
			return spares;

		array<IEntity> items = {};
		storage.GetAll(items);
		foreach (IEntity item : items)
		{
			BaseMagazineComponent magazine = BaseMagazineComponent.Cast(item.FindComponent(BaseMagazineComponent));
			if (magazine)
				spares.Insert(magazine);
		}

		return spares;
	}

	//------------------------------------------------------------------------------------------------
	//! \return the fullest spare magazine, null if all are empty
	BaseMagazineComponent FindSpare()
	{
		BaseMagazineComponent best;
		int most;
		foreach (BaseMagazineComponent spare : GetSpares())
		{
			if (spare.GetAmmoCount() <= most)
				continue;

			most = spare.GetAmmoCount();
			best = spare;
		}

		return best;
	}

	//------------------------------------------------------------------------------------------------
	//! \return the next spare magazine that is not full, or any if all are full
	BaseMagazineComponent FindSpareToFill()
	{
		BaseMagazineComponent any;
		foreach (BaseMagazineComponent spare : GetSpares())
		{
			any = spare;
			if (spare.GetAmmoCount() < spare.GetMaxAmmoCount())
				return spare;
		}

		return any;
	}

	//------------------------------------------------------------------------------------------------
	bool CanLoad()
	{
		if (m_bLoading)
			return false;

		BaseMagazineComponent gun = GetGunMagazine();
		BaseMagazineComponent spare = FindSpare();
		return gun && spare && spare.GetAmmoCount() > gun.GetAmmoCount();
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
		if (!gun)
			return;

		// somebody may have refilled the gun during the loading time
		int left = Math.Min(m_iLeft + gun.GetAmmoCount(), gun.GetMaxAmmoCount());
		m_iLeft = 0;
		if (!spare || spare.GetAmmoCount() <= left)
		{
			gun.SetAmmoCount(left);
			return;
		}

		gun.SetAmmoCount(spare.GetAmmoCount());
		spare.SetAmmoCount(left);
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

//! At the gun, for the soldier who stands in the hatch behind it: load a full magazine before the current one is empty
class Andx_FennekLoadAction : ScriptedUserAction
{
	protected Andx_FennekLoaderComponent m_Loader;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Loader = Andx_FennekLoaderComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekLoaderComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (!m_Loader || (!m_Loader.IsLoading() && !m_Loader.CanLoad()))
			return false;

		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || !character.IsInVehicle())
			return false;

		BaseCompartmentSlot seat = character.GetCompartmentAccessComponent().GetCompartment();
		return seat && seat.GetOwner() == GetOwner() && seat.IsOccupantTurnedOut();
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

//! At an ammunition vehicle: refills the spare magazines, one after the other. The game's support station fills whatever magazine this action names.
class Andx_FennekResupplySparesAction : SCR_ResupplyTurretBeltSupportStationAction
{
	protected Andx_FennekLoaderComponent m_Loader;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Loader = Andx_FennekLoaderComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekLoaderComponent));
		super.Init(pOwnerEntity, pManagerComponent);
	}

	//------------------------------------------------------------------------------------------------
	protected void ChooseSpare()
	{
		m_Magazine = null;
		if (m_Loader)
			m_Magazine = m_Loader.FindSpareToFill();
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChooseSpare();
		return super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		ChooseSpare();
		return super.CanBePerformedScript(user);
	}
}
