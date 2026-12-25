enum TTT_EFennekCamouflage
{
	NONE,
	FABRIC,
	LEAVES,
	CONIFER
}

[ComponentEditorProps(category: "TTT/Fennek", description: "Camouflage on the hull and both doors, which players can attach and remove")]
class TTT_FennekCamouflageComponentClass : ScriptComponentClass
{
}

//! The camouflage parts exist separately on every machine, only the kind is replicated.
class TTT_FennekCamouflageComponent : ScriptComponent
{
	protected static const int INTERVAL = 1000;
	protected static const float MAX_SPEED = 0.5; // m/s

	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Camouflage at the start. The slots must hold the matching parts", enums: ParamEnumArray.FromEnum(TTT_EFennekCamouflage))]
	protected TTT_EFennekCamouflage m_eStart;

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

	[RplProp(onRplName: "Apply")]
	protected TTT_EFennekCamouflage m_eKind;

	protected TTT_EFennekCamouflage m_eApplied; // what the slots hold on this machine

	//------------------------------------------------------------------------------------------------
	TTT_EFennekCamouflage GetKind()
	{
		return m_eKind;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true if this version of the vehicle has parts of that kind
	bool HasKind(TTT_EFennekCamouflage kind)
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
	void SetKind(TTT_EFennekCamouflage kind)
	{
		if (kind == m_eKind || (kind != TTT_EFennekCamouflage.NONE && !HasKind(kind)))
			return;

		m_eKind = kind;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	protected void GetParts(TTT_EFennekCamouflage kind, out ResourceName hull, out ResourceName doorL, out ResourceName doorR)
	{
		switch (kind)
		{
			case TTT_EFennekCamouflage.FABRIC:
				hull = m_sFabric;
				doorL = m_sFabricDoorL;
				doorR = m_sFabricDoorR;
				break;

			case TTT_EFennekCamouflage.LEAVES:
				hull = m_sLeaves;
				doorL = m_sLeavesDoorL;
				doorR = m_sLeavesDoorR;
				break;

			case TTT_EFennekCamouflage.CONIFER:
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
		if (m_eApplied == m_eKind)
			return;

		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		ResourceName hull, doorL, doorR;
		GetParts(m_eKind, hull, doorL, doorR);
		Fill(slots.GetSlotByName("Camouflage"), hull);
		Fill(slots.GetSlotByName("Camouflage_Door_L"), doorL);
		Fill(slots.GetSlotByName("Camouflage_Door_R"), doorR);
		m_eApplied = m_eKind;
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
class TTT_FennekCamouflageAction : ScriptedUserAction
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "What to attach. NONE removes", enums: ParamEnumArray.FromEnum(TTT_EFennekCamouflage))]
	protected TTT_EFennekCamouflage m_eKind;

	[Attribute(defvalue: "Remove camouflage", desc: "Text of the action")]
	protected string m_sText;

	protected TTT_FennekCamouflageComponent m_Camouflage;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Camouflage = TTT_FennekCamouflageComponent.Cast(pOwnerEntity.FindComponent(TTT_FennekCamouflageComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Camouflage || !character || character.IsInVehicle() || m_Camouflage.IsDestroyed())
			return false;

		bool bare = m_Camouflage.GetKind() == TTT_EFennekCamouflage.NONE;
		if (m_eKind == TTT_EFennekCamouflage.NONE)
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
