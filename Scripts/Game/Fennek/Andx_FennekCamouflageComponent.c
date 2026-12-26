enum Andx_EFennekCamouflage
{
	NONE,
	FABRIC,
	LEAVES,
	CONIFER
}

[ComponentEditorProps(category: "Andx/Fennek", description: "Camouflage on the hull and both doors and the mesh covers of the windows, which players can attach and remove")]
class Andx_FennekCamouflageComponentClass : ScriptComponentClass
{
}

//! The camouflage parts exist separately on every machine, only the kind is replicated.
class Andx_FennekCamouflageComponent : ScriptComponent
{
	protected static const int INTERVAL = 1000;
	protected static const float MAX_SPEED = 0.5; // m/s

	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Camouflage at the start. The slots must hold the matching parts", enums: ParamEnumArray.FromEnum(Andx_EFennekCamouflage))]
	protected Andx_EFennekCamouflage m_eStart;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Fabric cover: hull. Empty: not offered", params: "et")]
	protected ResourceName m_sFabric;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Fabric cover: left door", params: "et")]
	protected ResourceName m_sFabricDoorL;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Fabric cover: right door", params: "et")]
	protected ResourceName m_sFabricDoorR;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Leaves: hull. Empty: not offered", params: "et")]
	protected ResourceName m_sLeaves;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Leaves: left door", params: "et")]
	protected ResourceName m_sLeavesDoorL;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Leaves: right door", params: "et")]
	protected ResourceName m_sLeavesDoorR;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Conifer: hull. Empty: not offered", params: "et")]
	protected ResourceName m_sConifer;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Conifer: left door", params: "et")]
	protected ResourceName m_sConiferDoorL;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Conifer: right door", params: "et")]
	protected ResourceName m_sConiferDoorR;

	[Attribute(uiwidget: UIWidgets.ResourceNamePicker, desc: "Mesh covers against reflections of the windows. Empty: not offered", params: "et")]
	protected ResourceName m_sWindowCovers;

	[Attribute(defvalue: "0", desc: "Window covers attached at the start")]
	protected bool m_bWindowCoversAtStart;

	[RplProp(onRplName: "Apply")]
	protected Andx_EFennekCamouflage m_eKind;

	[RplProp(onRplName: "Apply")]
	protected bool m_bWindowCovers;

	// what the slots hold on this machine
	protected Andx_EFennekCamouflage m_eApplied;
	protected bool m_bWindowCoversApplied;

	//------------------------------------------------------------------------------------------------
	Andx_EFennekCamouflage GetKind()
	{
		return m_eKind;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true if this version of the vehicle has parts of that kind
	bool HasKind(Andx_EFennekCamouflage kind)
	{
		ResourceName hull, doorL, doorR;
		GetParts(kind, hull, doorL, doorR);
		return !hull.IsEmpty();
	}

	//------------------------------------------------------------------------------------------------
	bool IsStanding()
	{
		Physics physics = GetOwner().GetPhysics();
		return !physics || physics.GetVelocity().Length() < MAX_SPEED;
	}

	//------------------------------------------------------------------------------------------------
	bool IsDestroyed()
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(GetOwner().FindComponent(SCR_DamageManagerComponent));
		return damage && damage.GetState() == EDamageState.DESTROYED;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: change the camouflage for everybody
	void SetKind(Andx_EFennekCamouflage kind)
	{
		if (kind == m_eKind || (kind != Andx_EFennekCamouflage.NONE && !HasKind(kind)))
			return;

		m_eKind = kind;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	bool HasWindowCovers()
	{
		return !m_sWindowCovers.IsEmpty();
	}

	//------------------------------------------------------------------------------------------------
	bool AreWindowCoversAttached()
	{
		return m_bWindowCovers;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: attach or remove the window covers for everybody
	void SetWindowCovers(bool attached)
	{
		if (attached == m_bWindowCovers || !HasWindowCovers())
			return;

		m_bWindowCovers = attached;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	protected void GetParts(Andx_EFennekCamouflage kind, out ResourceName hull, out ResourceName doorL, out ResourceName doorR)
	{
		switch (kind)
		{
			case Andx_EFennekCamouflage.FABRIC:
				hull = m_sFabric;
				doorL = m_sFabricDoorL;
				doorR = m_sFabricDoorR;
				break;

			case Andx_EFennekCamouflage.LEAVES:
				hull = m_sLeaves;
				doorL = m_sLeavesDoorL;
				doorR = m_sLeavesDoorR;
				break;

			case Andx_EFennekCamouflage.CONIFER:
				hull = m_sConifer;
				doorL = m_sConiferDoorL;
				doorR = m_sConiferDoorR;
				break;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Runs regularly too, so that players who join later get the current state
	protected void Apply()
	{
		if (m_eApplied == m_eKind && m_bWindowCoversApplied == m_bWindowCovers)
			return;

		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		if (m_eApplied != m_eKind)
		{
			ResourceName hull, doorL, doorR;
			GetParts(m_eKind, hull, doorL, doorR);
			Fill(slots.GetSlotByName("Camouflage"), hull);
			Fill(slots.GetSlotByName("Camouflage_Door_L"), doorL);
			Fill(slots.GetSlotByName("Camouflage_Door_R"), doorR);
			m_eApplied = m_eKind;
		}

		if (m_bWindowCoversApplied != m_bWindowCovers)
		{
			ResourceName covers;
			if (m_bWindowCovers)
				covers = m_sWindowCovers;

			Fill(slots.GetSlotByName("Window_Covers"), covers);
			m_bWindowCoversApplied = m_bWindowCovers;
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void Fill(EntitySlotInfo slot, ResourceName part)
	{
		if (!slot)
			return;

		IEntity old = slot.GetAttachedEntity();
		if (old)
		{
			slot.DetachEntity(false);
			SCR_EntityHelper.DeleteEntityAndChildren(old);
		}

		if (part.IsEmpty())
			return;

		Resource prefab = Resource.Load(part);
		if (!prefab.IsValid())
			return;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		GetOwner().GetWorldTransform(params.Transform);
		IEntity entity = GetGame().SpawnEntityPrefabLocal(prefab, GetOwner().GetWorld(), params);
		if (entity)
			slot.AttachEntity(entity);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		m_eKind = m_eStart;
		m_eApplied = m_eStart;
		m_bWindowCovers = m_bWindowCoversAtStart;
		if (GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Apply, INTERVAL, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Apply);

		super.OnDelete(owner);
	}
}

//! At both rear sides, from outside: attach one kind of camouflage, or remove what is there (kind NONE).
class Andx_FennekCamouflageAction : ScriptedUserAction
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "What to attach. NONE removes", enums: ParamEnumArray.FromEnum(Andx_EFennekCamouflage))]
	protected Andx_EFennekCamouflage m_eKind;

	[Attribute(defvalue: "Remove camouflage", desc: "Text of the action")]
	protected string m_sText;

	protected Andx_FennekCamouflageComponent m_Camouflage;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Camouflage = Andx_FennekCamouflageComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekCamouflageComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Camouflage || !character || character.IsInVehicle() || m_Camouflage.IsDestroyed())
			return false;

		bool bare = m_Camouflage.GetKind() == Andx_EFennekCamouflage.NONE;
		if (m_eKind == Andx_EFennekCamouflage.NONE)
			return !bare;

		return bare && m_Camouflage.HasKind(m_eKind);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (m_Camouflage && m_Camouflage.IsStanding())
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Camouflage.SetKind(m_eKind);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = m_sText;
		return true;
	}
}

//! Beside the windscreen on both sides, from outside: attach or remove the mesh covers of all windows.
class Andx_FennekWindowCoverAction : ScriptedUserAction
{
	[Attribute(defvalue: "1", desc: "True attaches, false removes")]
	protected bool m_bAttach;

	protected Andx_FennekCamouflageComponent m_Camouflage;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Camouflage = Andx_FennekCamouflageComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekCamouflageComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Camouflage || !character || character.IsInVehicle() || m_Camouflage.IsDestroyed())
			return false;

		return m_Camouflage.HasWindowCovers() && m_Camouflage.AreWindowCoversAttached() != m_bAttach;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (m_Camouflage && m_Camouflage.IsStanding())
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Camouflage.SetWindowCovers(m_bAttach);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_bAttach)
			outName = "Attach window covers";
		else
			outName = "Remove window covers";

		return true;
	}
}
